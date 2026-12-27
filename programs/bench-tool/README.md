# Bench program (`outil-banc`)

A small Rust program. It loads one model of the Soufflé app, reads a list of clips and writes the texts, times and memory. It was used for the lines marked `"voie": "outil"` in `data/outputs/` and for the "Program" columns of `results/memory.md`. The main result does not use it: its 8,692 lines all come from the app itself. Licence: GPL-3.0-or-later. Its feeding of the engine copies the `--transcribe-file` command of the app.

## Is this the version that was used?

Yes, as far as the files on the author's Mac can show:

| Evidence | Value |
|---|---|
| Program used, sha256 | `2317428083b61917cb0d32b2c6d0e051ae88ebea979d5cd0a02fff5949b3335b`, same as in `checksums/tested-files/empreintes-programmes.txt` |
| Compiled | 24 December 2026, 16:58:53 to 16:59:23, from the original folder. The first measurement started at 17:03:19 |
| Link between source and build | The build record kept by Cargo holds the date of the newest source file, `src/main.rs`: 1798149184.654671045. The file kept today has exactly this date, to the nanosecond |
| Link between build and program used | Same build identifier (`7B852489-9EC3-3301-8C6C-A61FBFE4F49C`) and same code. Only the signature differs: the program was signed again when it was copied into the test app |

Limit: Cargo recorded the date of the source, not its sha256. No commit holds this source.

## Changed lines

One line differs from the original, in `Cargo.toml`: a private folder was replaced.

```text
line 10, before: souffle = { path = "<private folder>/app" }
line 10, after:  souffle = { path = "../../../souffle/app" }
```

`Cargo.lock`, `build.rs` and `src/main.rs` are identical to the originals. Fingerprints: `checksums/originals.tsv`.

## Compile

macOS on Apple silicon, with the build tools of the app (Rust, Xcode tools, CMake). Put the app next to this repository, at the tested commit:

```sh
git clone https://github.com/damione1/souffle
git -C souffle checkout cbeee7b663c0b27ad7e25a5e85a7be2441452ba0
cd souffle-benchmark/programs/bench-tool
MACOSX_DEPLOYMENT_TARGET=11.0 CMAKE_POLICY_VERSION_MINIMUM=3.5 cargo build --release --locked
```

Checked on 26 December 2026 with rustc 1.100.0, on the author's Mac, from a separate copy: it compiles. The result has the same size as the original build, but not the same bytes, so its fingerprint is different. The folders were different, and folder names are written into the program. The new program was not used for any measurement.

## Run

One argument: a JSON file that gives the model, the options and the list of clips. `programs/precision/serie.py` writes this file. The variable `SOUFFLE_APP_IDENTIFIER` must name a test profile that starts with `com.souffle.desktop.banc`, so that the program never touches the profile of the real app.
