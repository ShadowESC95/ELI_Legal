Governed legal case preparation: it takes the papers in a dispute, establishes what is said and by whom, finds and checks the law, and assembles a source-linked analysis for a named human to review. It renders no verdict.

**A high-risk AI system under the EU AI Act (Article 6(2) and Annex III, point 8(a)). It has not been conformity-assessed or validated on real matters, and it is not legal advice.** Read the [documentation](https://github.com/ShadowESC95/ELI_Legal/blob/@TAG@/docs/README.md), starting with the legal overview, before using it on a matter.

## New in this version

- **The Mac apps open on the Macs they are for.** They were built for the build machine's own macOS 15, and an older Mac refused them. They are now built for macOS 14 on Apple silicon and macOS 13.5 on Intel, an older Mac is told so in plain words, and a release is published only once macOS has opened the finished download on both kinds of Mac.
- **Any graphics card, and tested before it is used.** NVIDIA, AMD, Intel and built-in graphics, and the cards in Macs of both kinds, are used without installing anything. ELI Legal first compares each card's answers with the processor's on your computer; a card that gives other answers is left out and Settings says so. The first use of a model takes up to half a minute longer for this, once.
- **Scans are read on a Mac.** The app opened from the Finder did not see the Tesseract and Poppler that Homebrew or MacPorts installed; it does now.
- **An icon of its own.** The ELI ring with LEGAL in it, in the window, the installers, the desktop entries and the web pages.
- **pypdf 7.4.2,** so a crafted PDF cannot make reading it use up the memory.

## Still to know

- Benchmarks measure retrieval and linking against answers fixed in advance on public legislation. They are not a measure of accuracy on real matters, which has not been done. Before a real matter is relied on, an authorisation needs that evaluation as evidence, and a lawyer's validation of the legal-system packs.
- Case law's later treatment (overruled, distinguished) needs a licensed citator source; the open databases ELI Legal reads do not supply it, so a case's standing goes to a person.
- Tesseract and Poppler are not included in the installers: install Tesseract for photographs and scans to be read, and Poppler as well for scanned PDF pages.
- The keys are kept in the secrets folder on the same machine: they protect a copy of the data folder, a backup or a disk image made without it, not the machine itself. Keep the machine on an encrypted disk (BitLocker, FileVault, LUKS) and back up the secrets folder with the data folder, stored apart: a lost key is lost data.
- A repeal of part of a subsection, or of words within it, is not detected; a consolidated EU text is documentation, not the authentic text.

## Which file

| Your system | Download |
|---|---|
| Linux, nothing to install | `ELI_Legal-…-linux-x86_64.AppImage`: `chmod +x` it and run it |
| Linux, installed for your user | `ELI_Legal-…-linux-x86_64.run`: `sh <file>` (and `--uninstall` to remove) |
| Debian, Ubuntu | `eli-legal_…_amd64.deb`: `sudo apt install ./<file>` |
| Windows 10 or 11, 64-bit | `ELI_Legal-…-windows-x64-setup.exe` |
| macOS 14 or newer, Apple silicon (M1 and later) | `ELI_Legal-…-macos-arm64.dmg` |
| macOS 13.5 or newer, Intel | `ELI_Legal-…-macos-x86_64.dmg` |

Every one of them includes the desktop application, the server with its browser application (`eli-legal serve`), and the command line. Your matters, the audit ledger and its key are kept in your user data folder, apart from the program; removing the program never removes them.

## Before you run it

- **These builds are not signed.** Windows SmartScreen and macOS Gatekeeper will warn. On a Mac: open it, click **Done**, then System Settings → Privacy & Security → **Open Anyway**, once. Check your download against `SHA256SUMS` first: `sha256sum -c SHA256SUMS --ignore-missing`.
- **Seven days without a licence key,** from the first use, for practice matters only. After that, and for any real matter, it needs a key: one for ELI Legal, or an ELI v3 key that includes it. The terms are in `LICENSE`, shipped with every build.
- The Linux builds are made on Ubuntu 22.04 and run there and on anything newer.

## What was tested

- **Linux:** the installer was installed, run through the synthetic dispute from filing to an approved, released report, and uninstalled; the AppImage ran the same dispute, and its desktop window was opened on a virtual display and typed into.
- **Windows:** the program ran the synthetic dispute; the setup program was installed silently, started and uninstalled. The desktop application was not opened by a person.
- **macOS (Intel and Apple silicon):** every file in the app was checked for the processor and macOS it needs, macOS opened the finished disk image on each kind, and the program ran the synthetic dispute. No person has used it on a Mac yet.
- **Graphics:** two NVIDIA cards, through Vulkan and through CUDA. No AMD or Intel card has been tried yet, in a PC or in a Mac.
- The test suite (desktop application, server, browser application, security, the whole lifecycle, the benchmarks) passes on Linux, Windows and macOS.
- **Licensing:** the trial starting on first use and covering practice matters only (a real matter refused on a trial, in the services and the deployment gate); the trial not restarted by deleting its record or moving the data folder; an ended trial key starting no second trial; a key entered during the trial; the licence window entering a key and activating a purchase by itself, letting the store through the network guard for that request alone, and sending nothing with hard offline on; `eli-legal licence buy`.

Installation and first steps: [docs/6_manuals/01_installation.md](https://github.com/ShadowESC95/ELI_Legal/blob/@TAG@/docs/6_manuals/01_installation.md).
