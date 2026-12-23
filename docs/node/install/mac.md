# Mac

## Getting Started

### Prerequisites

Install [Eclipse Temurin 11](https://adoptium.net/temurin/releases/?version=11) for macOS. Choose the build for Apple silicon or Intel. Check the runtime from a terminal with `java -version`.

Download the JAR and follow [manual setup](manual.md) to configure local API access and start the node.

You can track the status of the sync by comparing the heights found in [127.0.0.1:9053/info](http://127.0.0.1:9053/info) to the ones on the [explorer](https://explorer.ergoplatform.com/en/).

Please see the [troubleshooting page](troubleshooting.md) for more information.

## Run each startup

- Open System Preferences > Users & Groups > User ID (your nickname on the right)
- Now select the Login items tab .

To add the jar as a startup item, you'll need to create a wrapper shell script, set the permissions to allow execute, and then add it by pressing + and selecting the script.
