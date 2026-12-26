---
tags:
  - Node
  - Installation
  - Build
  - Source Code
  - SBT
  - Development
  - Release Candidate
  - SNAPSHOT
  - Dependencies
  - Troubleshooting
---

# Handling SNAPSHOT Dependencies When Building Ergo Node

When [building the Ergo node from source](build-from-source.md), especially when working with development branches or Release Candidates (RCs), you might encounter build failures related to `SNAPSHOT` dependencies.

## The Problem

A `SNAPSHOT` is a development build. If sbt cannot resolve it, check which version, repository and Scala binary version the node expects. A missing artifact, a repository access problem and a Scala version mismatch need different fixes.

## The Solution: `sbt publishLocal`

If the required build is unavailable remotely, [`publishLocal`](https://www.scala-sbt.org/1.x/docs/Publishing.html) can install it in your local Ivy repository, usually `~/.ivy2/local`. Use a trusted source revision. Loading an sbt project runs build code.

## Steps

The example below reconstructs the dependency selection for **Ergo v6.0.0-RC2**, a historical release candidate. Start in a clean node checkout named `ergo` with that tag selected. Run the commands in order, stopping on any error. For other versions, use the revisions and Scala versions from their own builds.

1. **Identify the required dependency.**
    * The node’s [build](https://github.com/ergoplatform/ergo/blob/v6.0.0-RC2/build.sbt#L42-L47) requests this version unless `SIGMASTATE_VERSION` overrides it.

      ```scala
      val sigmaStateVersion = "5.0.14-518-ca2df921-SNAPSHOT"
      ```

    * This node build [defaults to Scala 2.12.18](https://github.com/ergoplatform/ergo/blob/v6.0.0-RC2/build.sbt#L6-L14). With sbt’s `%%` dependency syntax, it needs `sigma-state_2.12`. A `sigma-state_2.13` build cannot satisfy that dependency.

2. **Clone the dependency beside the node checkout.**
    * Use a full clone with tags. [This dependency derives its version from Git](https://github.com/ergoplatform/sigmastate-interpreter/blob/ca2df921254717c52bcf5459af3f9756233bc2d0/build.sbt#L78-L81).

      ```bash
      cd .. && git clone https://github.com/ergoplatform/sigmastate-interpreter.git
      ```

3. **Select the matching revision.**
    * Check out the [commit identified by `ca2df921`](https://github.com/ergoplatform/sigmastate-interpreter/commit/ca2df921254717c52bcf5459af3f9756233bc2d0). When investigating a different SNAPSHOT, confirm the revision with the project’s release notes or maintainers.

      ```bash
      cd sigmastate-interpreter &&
        git checkout --detach ca2df921254717c52bcf5459af3f9756233bc2d0
      ```

4. **Verify the version and publish locally.**
    * [This revision defaults to Scala 2.13](https://github.com/ergoplatform/sigmastate-interpreter/blob/ca2df921254717c52bcf5459af3f9756233bc2d0/build.sbt#L61-L64). [Select Scala 2.12.18](https://www.scala-sbt.org/1.x/docs/Cross-Build.html) for each sbt invocation.

      ```bash
      sbt "++ 2.12.18" "show sigma / scalaVersion" "show sigma / version"
      ```

    * Check that the `sigma` project reports `2.12.18` and `5.0.14-518-ca2df921-SNAPSHOT`. If either differs, stop and check the revision, tags and build settings before publishing.

      ```bash
      sbt "++ 2.12.18" publishLocal
      ```

5. **Return to the node checkout and build.**
    * Confirm that `SIGMASTATE_VERSION` is unset or matches the version you just published.

      ```bash
      cd ../ergo && sbt assembly
      ```

For multiple missing dependencies, verify and publish each one under the coordinates the node requests before building the node.
