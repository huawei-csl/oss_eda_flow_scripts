## ⚠️ Disclaimer

This repository is not intended to be used as a standalone project. It is designed to be used together with the `oss_eda_base` environment. Run all setup and synthesis commands from within an `oss_eda_base` container; refer to `oss_eda_base` for container setup and invocation.

---

<div align="center">

# 🛠️ Scripts for Open-Source Synthesis

A minimal, customizable template for RTL synthesis with open-source tools (Yosys).

</div>

---

## 📚 Table of Contents

- [General Information](#general-information)
  - [License and Attribution](#license-and-attribution)
- [Usage](#usage)
  - [1. Clone the Repository](#1-clone-the-repository)
  - [2. Adapt Scripts to Your Design](#2-adapt-scripts-to-your-design)
    - [Create a New Branch](#create-a-new-branch)
    - [Modify Script Files](#modify-script-files)
  - [3. Add Your Design as Submodule](#3-add-your-design-as-submodule)
  - [4. Run Synthesis](#4-run-synthesis)
- [Tutorial Resources](#tutorial-resources)

---

## 🧾 General Information

### License

This project reuses and modifies code originally distributed by ETH Zurich and the PULP team under the Apache License 2.0, as found in the [croc](https://github.com/pulp-platform/croc) repository.
See LICENSE.md for details.

---

## 🚀 Usage

### 1. Clone the Repository

Use `--recursive` to fetch all submodules:

```bash
git clone --recursive <repo-url>
# OR
git submodule update --init --recursive
```

---

### 2. Adapt Scripts to Your Design

#### Create a New Branch

We recommend working on a dedicated branch:

```bash
git switch -c dev/<your-branch>
```

#### Modify Script Files

Edit the following files to reflect your design-specific configuration:

```bash
Bender.yml
synth/project-synth.mk
```

---

### 3. Add Your Design as Submodule

To include your RTL and testbench sources:

```bash
git submodule add <git_repo_url> hw/<design_name>
```

Your design is expected to be structured as:

- `hdl/` — RTL source files
- `test/` — Testbench + Cocotb Makefile

---

### 4. Run Synthesis

All steps in this section must be executed inside an `oss_eda_base` container. See the `oss_eda_base` project for how to launch the container, then open a shell inside it and run the following commands from this repository root.

Package dependencies and build the flattened Verilog with sv2v:

```bash
make pickle
```

- Bender downloads dependencies to `.bender/` and generates `Bender.lock`.
- Morty packages modules into `pickle/mydesign_morty.sv`.
- SVASE simplifies SystemVerilog into `pickle/mydesign_svase.sv`.
- sv2v converts to Verilog `pickle/mydesign_sv2v.v`.

Run Yosys synthesis:

```bash
make run-yosys
```

Resulting netlist is written to `synth/out/<name>_yosys.v`.

---

## 🧩 Attribution Summary

This project includes or adapts portions of [pulp-platform/croc](https://github.com/pulp-platform/croc).
Please preserve original license headers where present.
