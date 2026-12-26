---
tags:
  - Node
  - Installation
  - Build
  - Source Code
  - SBT
  - Development
  - Release Candidate
---

# Building the Ergo Node from Source

While downloading the pre-compiled JAR from the [Ergo GitHub releases page](https://github.com/ergoplatform/ergo/releases/) is recommended for most users, you might need to build the node from source if you:

* Need a specific version not available as a pre-compiled JAR (e.g., a specific development commit or Release Candidate).
* Want to contribute to Ergo node development.
* Prefer compiling the software yourself.

## Prerequisites

* **Git:** [Install Git](https://git-scm.com/downloads) if you don't have it.
* **Java Development Kit (JDK):** Match the JDK used to build the version you selected. For example, the [v6.0.8 release workflow](https://github.com/ergoplatform/ergo/blob/v6.0.8/.github/workflows/release-binaries.yml#L89-L101) uses Temurin 8.
* **SBT (Scala Build Tool):** [Install SBT](https://www.scala-sbt.org/download.html).

## Build Steps

1. **Clone Repository:**

    ```bash
    git clone https://github.com/ergoplatform/ergo.git
    ```

2. **Navigate to Directory:**

    ```bash
    cd ergo
    ```

3. **Select a version.** A fresh clone starts on the default branch. For a release, verify the tag and check it out explicitly. The following example selects `v6.0.8`. Replace the tag to build another release.

    ```bash
    git checkout --detach refs/tags/v6.0.8
    ```

4. **Handle SNAPSHOT Dependencies (If Applicable):**
    * Some development versions, especially **Release Candidates**, may depend on unreleased `SNAPSHOT` versions of libraries (like `sigmastate-interpreter`). If a required artifact is unavailable from the configured repositories, you can build the matching revision and publish it locally. Check the Scala version too.
    * **See the dedicated guide: [Handling SNAPSHOT Dependencies](snapshot-dependencies.md)**

5. **Compile the JAR:**
    * Run the SBT `assembly` task. This compiles the code and packages the node and all its dependencies into a single executable JAR file.

      ```bash
      sbt assembly
      ```

6. **Locate the JAR.** The [v6.0.8 build](https://github.com/ergoplatform/ergo/blob/v6.0.8/build.sbt#L7-L13) defaults to Scala 2.12 and names the assembly [`ergo-<version>.jar`](https://github.com/ergoplatform/ergo/blob/v6.0.8/build.sbt#L127). Look under `target/scala-2.12/` for this version. If you chose a different Scala version, check its matching target directory.

## Alternative: Docker Build

You can also build and run the node using Docker. See the [Docker setup guide](docker.md) for instructions.

After successfully building the JAR, proceed with [Setting Up Your Node](manual.md#setting-up-your-node) as described in the main manual installation guide.
