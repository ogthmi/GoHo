# Exact mode: sends files into a VM byte for byte, using only an English keyboard.
#
# How it works:
# 1. Pack the files into .zip (Windows) or .tar.gz (Linux), keeping the folder structure,
#    then base64: only letters, digits and + / =, which any US keyboard can type.
# 2. Split into short lines, each with an index and a checksum (first 4 hex chars of SHA-256).
# 3. Type a decoder into PowerShell (Windows) or a Terminal (Linux). It reads the lines,
#    drops lines with a bad checksum, joins them, checks the package SHA-256 and extracts it.
# 4. The data is typed twice. A line garbled the first time is filled in by the second pass,
#    so nothing has to be fixed by hand.
# Only built-in tools are used: PowerShell 5+ (.NET ZipArchive) on Windows, sh + base64 + tar on Linux.

import base64
import hashlib
import io
import tarfile
import time
import zipfile

TARGET_WINDOWS = "windows"
TARGET_LINUX = "linux"
END_MARK = "GOHO-END"
LINE_WIDTH = 76


def _h4(index, chunk):
    # Checksum of one line: first 4 hex chars of the SHA-256 of "index chunk".
    # It covers the index too, so a line that lost a digit ("12" -> "2") is rejected.
    return hashlib.sha256(("%d %s" % (index, chunk)).encode("ascii")).hexdigest()[:4]


# Decoder = a function DEFINITION (long, installed once per VM) + a short CALL line (typed every time).
# The function reads the lines and drops bad ones. If lines are missing, it prints them and KEEPS WAITING:
# retyping those lines + GOHO-END (the Resend button) finishes it, no need to start over.
# Never name a PowerShell function after a built-in alias (e.g. H = Get-History).
WINDOWS_DEF = (
    "function GohoRecv($n,$z){$d=@{};$k=[Security.Cryptography.SHA256CryptoServiceProvider]::new();"
    "function GohoHex($b){-join($k.ComputeHash($b)|%{$_.ToString('x2')})};"
    "\"GOHO: receiving $n lines...\";"
    "do{while(($l=[Console]::ReadLine()) -ne $null -and $l -ne '@END@'){$p=-split $l;"
    "if($p.Count -eq 3 -and !$d.ContainsKey($p[0]) -and "
    "(GohoHex([Text.Encoding]::ASCII.GetBytes($p[0]+' '+$p[2]))).StartsWith($p[1])){$d[$p[0]]=$p[2]}};"
    "$m=@(0..($n-1)|?{!$d.ContainsKey(\"$_\")});"
    "if($m.Count){\"GOHO MISSING LINES: $m\"}}while($m.Count -and $l -ne $null);if($m.Count){return};"
    "$b=[Convert]::FromBase64String(-join(0..($n-1)|%{$d[\"$_\"]}));"
    "if(!(GohoHex $b).StartsWith($z)){'GOHO ERROR: checksum mismatch';return};"
    # Extract the .zip with .NET (not tar.exe: it can't read Vietnamese file names)
    "Add-Type -AssemblyName System.IO.Compression;"
    "$a=[IO.Compression.ZipArchive]::new([IO.MemoryStream]::new($b));$c=0;$r=$pwd.ProviderPath;"
    "foreach($e in $a.Entries){if($e.Name){$f=Join-Path $r $e.FullName;$null=md (Split-Path $f) -Force;"
    "$s=$e.Open();$o=[IO.File]::Create($f);$s.CopyTo($o);$o.Close();$s.Close();$c++}};$a.Dispose();"
    "\"GOHO OK: extracted $c file(s) to $r\"}"
)
# Installed once: the definition is saved to a file in the VM's home folder and loaded with iex,
# so ExecutionPolicy doesn't block it. Later runs (new window, reboot) type only the call line.
# If the file is missing: print an error and swallow the data up to GOHO-END (no junk runs as commands).
WINDOWS_INSTALL = "$s='@DEF@';[IO.File]::WriteAllText(\"@FILE@\",$s)"
WINDOWS_CALL = (
    "if(Test-Path \"@FILE@\"){iex(gc \"@FILE@\" -Raw);GohoRecv @N@ '@Z@'}"
    "else{'@MISSING@';while(($l=[Console]::ReadLine()) -ne $null -and $l -ne '@END@'){}}"
)

# No ! anywhere (interactive bash treats it as history expansion)
LINUX_DEF = (
    "goho_recv(){ n=$1;z=$2;f=$(mktemp);echo \"GOHO: receiving $n lines...\";"
    "while :;do e=;while IFS=' ' read -r i h x;do [ \"$i\" = @END@ ]&&{ e=1;break;};"
    "[ -n \"$x\" ]&&[ \"$(printf '%s %s' \"$i\" \"$x\"|sha256sum|cut -c1-4)\" = \"$h\" ]&&echo \"$i $x\">>\"$f\";done;"
    "sort -n -u -k1,1 \"$f\" -o \"$f\";"
    "m=$(awk -v n=\"$n\" '{s[$1]=1}END{for(i=0;i<n;i++)if(s[i]<1)printf \"%d \",i}' \"$f\");"
    "[ -z \"$m\" ]&&break;echo \"GOHO MISSING LINES: $m\";[ -n \"$e\" ]||break;done;"
    "if [ -z \"$m\" ];then cut -d' ' -f2 \"$f\"|tr -d '\\n'|base64 -d>\"$f.t\";"
    "if [ \"$(sha256sum<\"$f.t\"|cut -c1-16)\" = \"$z\" ];then tar -xzf \"$f.t\"&&"
    "echo \"GOHO OK: extracted $(tar -tzf \"$f.t\"|grep -vc '/$') file(s) to $(pwd)\";"
    "else echo 'GOHO ERROR: checksum mismatch';fi;fi;rm -f \"$f\" \"$f.t\";}"
)
LINUX_INSTALL = "cat >@FILE@ <<'GOHO_EOF'\n@DEF@\nGOHO_EOF"
LINUX_CALL = (
    "if [ -f @FILE@ ];then . @FILE@;goho_recv @N@ @Z@;"
    "else echo '@MISSING@';while read -r l;do [ \"$l\" = @END@ ]&&break;done;fi"
)
# Bump this when the decoder changes (the file name in the VM changes and the app reinstalls)
DECODER_VERSION = 3
MISSING_MSG = "GOHO ERROR: decoder not installed here (reinstall it from the Go Ho menu)"
# The call line carries only the first 16 hex chars of the package SHA-256 (enough to catch typos), to stay short
Z_LEN = 16


class TransferPackage:
    def __init__(self, files, target=TARGET_LINUX):
        # files: list of (name_in_package, bytes). Names use '/' for folders.
        # Windows: .zip (UTF-8 names) extracted with .NET. Linux: .tar.gz.
        self.files = [(n.replace("\\", "/").lstrip("/"), d) for n, d in files]
        self.target = target
        self.archive = self._zip() if target == TARGET_WINDOWS else self._targz()
        self.sha256 = hashlib.sha256(self.archive).hexdigest()
        b64 = base64.b64encode(self.archive).decode("ascii")
        self.chunks = [b64[i:i + LINE_WIDTH] for i in range(0, len(b64), LINE_WIDTH)] or [""]

    def _targz(self):
        buf = io.BytesIO()
        # 2 minutes in the past, to avoid 'time stamp in the future' warnings
        now = int(time.time()) - 120
        with tarfile.open(fileobj=buf, mode="w:gz", compresslevel=9, format=tarfile.PAX_FORMAT) as tar:
            for name, data in self.files:
                info = tarfile.TarInfo(name)
                info.size = len(data)
                info.mtime = now
                info.mode = 0o644
                tar.addfile(info, io.BytesIO(data))
        return buf.getvalue()

    def _zip(self):
        buf = io.BytesIO()
        stamp = time.localtime(time.time() - 120)[:6]
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for name, data in self.files:
                # Non-ASCII names get the UTF-8 flag (bit 11)
                info = zipfile.ZipInfo(name, date_time=stamp)
                info.compress_type = zipfile.ZIP_DEFLATED
                zf.writestr(info, data)
        return buf.getvalue()

    @property
    def raw_size(self):
        return sum(len(d) for _, d in self.files)

    def _target(self, target):
        return target or self.target

    # Folder in the VM where the decoder is saved (None = the user's home folder).
    decoder_home = None

    def decoder_file(self, target=None):
        name = ".goho%d" % DECODER_VERSION
        if self._target(target) == TARGET_WINDOWS:
            return "%s\\%s.ps1" % (self.decoder_home or "$HOME", name)
        return ("'%s/%s.sh'" % (self.decoder_home, name)) if self.decoder_home else "~/%s.sh" % name

    def decoder_definition(self, target=None):
        tpl = WINDOWS_DEF if self._target(target) == TARGET_WINDOWS else LINUX_DEF
        return tpl.replace("@END@", END_MARK)

    def install_command(self, target=None):
        # Saves the decoder in the VM (needed once per VM).
        win = self._target(target) == TARGET_WINDOWS
        definition = self.decoder_definition(target)
        if win:
            definition = definition.replace("'", "''")
        tpl = WINDOWS_INSTALL if win else LINUX_INSTALL
        return tpl.replace("@FILE@", self.decoder_file(target)).replace("@DEF@", definition)

    def decoder_call(self, target=None):
        tpl = WINDOWS_CALL if self._target(target) == TARGET_WINDOWS else LINUX_CALL
        return (tpl.replace("@FILE@", self.decoder_file(target)).replace("@MISSING@", MISSING_MSG)
                .replace("@END@", END_MARK).replace("@N@", str(len(self.chunks))).replace("@Z@", self.sha256[:Z_LEN]))

    def boot_command(self, target=None, install=True):
        # Lines to type before the data (each one ends with Enter).
        call = self.decoder_call(target)
        return (self.install_command(target) + "\n" + call) if install else call

    def data_lines(self):
        return ["%d %s %s" % (i, _h4(i, c), c) for i, c in enumerate(self.chunks)]

    def data_text(self, redundant=True):
        lines = self.data_lines()
        if redundant:
            lines = lines + lines
        return "\n".join(lines) + "\n" + END_MARK + "\n"

    def resend_text(self, indexes):
        # Retypes only the missing lines (indexes from "GOHO MISSING LINES: ..." in the VM).
        lines = self.data_lines()
        picked = [lines[i] for i in sorted(set(indexes)) if 0 <= i < len(lines)]
        return "\n".join(picked) + "\n" + END_MARK + "\n" if picked else ""

    def typed_length(self, target=None, redundant=True, install=True):
        return len(self.boot_command(target, install)) + 1 + len(self.data_text(redundant))
