# Windows

## Steps

1. Install [Eclipse Temurin 11](https://adoptium.net/temurin/releases/?version=11) for Windows and confirm the runtime with `java -version`.
2. Download the JAR and checksum from [Ergo releases](https://github.com/ergoplatform/ergo/releases/). [Verify the JAR](manual.md#preparing-your-environment) before launching it.
3. Create the data directory, such as `C:/ergo`, and make sure the account running the node can write to it. The [node checks an explicit directory at startup](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/src/main/scala/org/ergoplatform/settings/ErgoSettingsReader.scala#L73-L77).
4. Create `ergo.conf` in the folder with the JAR. Use your data directory in the example below.

```
ergo {
    directory = "C:/ergo"
    node {
        mining = false
    }
}
```

Before launching the node, add the [local REST API settings](manual.md#setting-up-your-node) to `ergo.conf` and follow the startup steps in that guide.

## WSL

See [this guide](https://www.windowscentral.com/install-windows-subsystem-linux-windows-10) or run this command in your terminal. This will enable the *Linux Subsystem* and allow you to execute as Linux.

```
Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Windows-Subsystem-Linux 
```

You can then follow the [Linux instructions](linux.md).

## Resources

- [How to set up and configure a full Ergo node on Windows - July, 2020](https://www.youtube.com/watch?v=fpEDJ1CM6ns)
