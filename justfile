set positional-arguments

# List recipes
default:
    @just --list

# Fetch the locked Blood dependencies
setup:
    blood pkg fetch

# Run CI's source checks, with the fixed seeds CI uses
check:
    python3 -B scripts/test_release.py
    blood pkg fetch
    blood check
    blood lint --dead --entry sap.main sap
    blood test
    blood test --guard --skip-tag fuzz,simulation
    blood test --asan --skip-tag fuzz,simulation
    blood test --engine vm --tag simulation --seeds 64
    blood test --engine vm --fuzz 1024 --tag fuzz
    blood build --release -o git-sap
    cd tools && blood check
    cd tools && blood lint --dead --entry tools.main tools
    cd tools && BLOOD_NO_VERDICT_CACHE=1 blood test

# Lint the CLI and tooling packages
lint:
    blood lint --dead --entry sap.main sap
    cd tools && blood lint --dead --entry tools.main tools

# Build and run git-sap (pass a command, e.g. `doctor`)
run *args: build
    ./git-sap "$@"

# Run the Blood tests
test:
    blood test

# Run many more simulation seeds and fuzz cases, starting at a seed
stress seed="1" sims="1024" cases="20000":
    blood test --engine vm --tag simulation --seeds {{quote(seed + ":" + sims)}}
    blood test --engine vm --tag fuzz --seeds {{quote(seed + ":" + cases)}}
    blood test --engine vm --tag fuzz --fuzz {{quote(cases)}}

# Build the release executable
build:
    blood build --release -o git-sap

# Install the binary, manual and shell completions for local use
install prefix=(env("HOME") / ".local"): build
    sh scripts/install.sh {{quote(prefix)}}

# Create and test a macOS archive in dist/ without publishing it
package: build
    python3 scripts/package.py
    sh scripts/test-package.sh
