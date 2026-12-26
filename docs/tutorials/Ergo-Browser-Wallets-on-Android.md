## Overview

For a mobile wallet, start with the [Ergo wallet app](https://ergoplatform.org/en/ergo-wallet-app/). If a dApp requires a browser extension, you can test [Nautilus](nautilus.md) or [SAFEW](safew.md) in an extension-capable Android browser, or try desktop Firefox inside Termux.

**Use an empty test wallet for compatibility checks.** Keep the recovery phrase of your funded wallet out of experimental browsers and dApps. Verify the publisher and extension ID against the wallet project's links before installing anything.

## Expectations

An extension can load and display addresses even when a dApp cannot connect. Check each step separately. Confirm the network and wallet address, connect to the intended site and make sure you can inspect and reject a request. Reject unexpected signing requests.

[Nautilus v2.2.0](https://github.com/nautls/nautilus-wallet/blob/8740a53f92d6439af02f70b9d279f846afd64e78/src/common/uiHelpers.ts#L24-L40) opens requests in a tab on Android or when popup windows are unavailable. Check the browser's open tabs if a prompt seems to be missing. Features vary between builds and stores.

## Android browser options { #supported-android-browsers }

[Quetta](https://www.quetta.net/), [Mises](https://www.mises.site/) and [Lemur](https://lemurbrowser.com/app/en.html) are examples of browsers people have used to try extensions. Confirm that your installed version supports the required store and extension. These examples do not certify a browser's security or compatibility.

## Getting Started (Quetta Browser & Mises Browser)

The steps below describe how to install and use the **Nautilus** or **Safew** Ergo wallet extensions on Android using browsers that support Chrome extensions.

---

### Option 1: Quetta Browser

1. **Install Quetta Browser**
   - Download [Quetta Browser](https://www.quetta.net/).
   - Install from a verified distribution channel and open the browser.

2. **Install the Wallet Extension**
   - After completing the initial setup tour, you will see a **Chrome Web Store shortcut** on the homepage.
   - Use this shortcut, or navigate manually to the Chrome Web Store and search for your preferred wallet:
     - [Nautilus on Chrome Web Store](https://chromewebstore.google.com/detail/nautilus-wallet/gjlmehlldlphhljhpnlddaodbjjcchai)
     - [Safew on Chrome Web Store](https://chromewebstore.google.com/detail/safew-simple-and-fast-erg/fmpbldieijjehhalgjblbpgjmijencll)
   - Tap **Add to Chrome** in the top-right corner and confirm installation.

3. **Verify Installation**
   - Open the main browser menu (three dots in the bottom-right corner near the address bar).
   - In the bottom row of icons, tap the **puzzle piece** icon to open the Extensions menu.
   - Confirm that the wallet extension appears in the list.
   - From this menu, you can manage extensions (enable private mode access, disable, or remove extensions).

4. **Open Wallet Extension Full-Screen**
   - To view Nautilus wallet in full screen as a new tab, click the **icon in the top-right corner** of the extension popup (an arrow pointing up out of a square).

5. **Test the Wallet**
   - Create a separate test wallet inside the verified extension.
   - Set a strong password.

---

### Option 2: Mises Browser

1. **Install Mises Browser**
   - Download [Mises Browser](https://www.mises.site/).
   - Install and launch the browser.

2. **Open the Extension Manager**
   - Tap the **puzzle piece** icon at the bottom of the screen (just left of the tabs icon).
   - Open the Extensions menu.
   - Chrome extension support is enabled by default, and a link to the Chrome Web Store is available here.

3. **Install the Wallet Extension**
   - Navigate to the Chrome Web Store:
     - [Nautilus on Chrome Web Store](https://chromewebstore.google.com/detail/nautilus-wallet/gjlmehlldlphhljhpnlddaodbjjcchai)
     - [Safew on Chrome Web Store](https://chromewebstore.google.com/detail/safew-simple-and-fast-erg/fmpbldieijjehhalgjblbpgjmijencll)
   - Tap **Add to Chrome** and approve the requested permissions.

4. **Access the Wallet**
   - Open the Extensions menu.
   - Launch Nautilus or Safew from the list.

5. **Open Nautilus Wallet Full-Screen**
   - Click the **icon in the top-right corner** of the extension popup to open it as a full-screen tab.

6. **Initialize the Wallet**
   - Create a separate test wallet inside the verified extension.
   - Set a strong password.

---

## Notes & Limitations

Popup rendering, background execution and notifications vary by device. Built-in tools and connections to external sites use different code paths. Test the specific feature you need before relying on it.

## Desktop Firefox with Termux and X11 { #advanced-setup-fully-functional-dapp-connector }

This option runs a desktop browser inside Android. It requires the Termux app, the Termux:X11 Android app and the X11 companion package. See the [Termux installation notes](https://github.com/termux/termux-app#installation) and [Termux:X11 instructions](https://github.com/termux/termux-x11#readme) for current requirements.

1. Install [Termux from F-Droid](https://f-droid.org/packages/com.termux/). This example uses that distribution. Check the project's signing and compatibility notes before changing installation sources.
2. Install `termux-x11-default-release.apk` from the [Termux:X11 nightly release](https://github.com/termux/termux-x11/releases/tag/nightly). The [sharedUid variant](https://github.com/termux/termux-x11#avoiding-slowdowns) requires the GitHub build of Termux. Open Termux and allow its initial setup to finish.
3. Update the packages, enable the X11 repository and install the desktop packages. Review any package changes before accepting.

    ```bash
    pkg update && pkg upgrade
    pkg install x11-repo
    pkg install termux-x11-nightly xfce firefox
    ```

4. Open the Termux:X11 app. In Termux, start the display server and Xfce together.

    ```bash
    termux-x11 :1 -xstartup "dbus-launch --exit-with-session xfce4-session"
    ```

    If the server is **already running on `:1`** and the desktop did not start, use a second Termux session to start Xfce on that same display.

    ```bash
    env DISPLAY=:1 dbus-launch --exit-with-session xfce4-session
    ```

5. In Xfce, open Firefox from the **Internet** menu. Check the [Nautilus](https://addons.mozilla.org/en-US/firefox/addon/nautilus/) or [SAFEW](https://addons.mozilla.org/en-US/firefox/addon/safew/) listing for compatibility with your Firefox build. Test the extension and connector with an empty wallet before considering this setup for regular use.

## Security Recommendations

- Write down your seed phrase and store it offline.
- Do **not** store seed phrases in screenshots or cloud storage.
- Lock your device and browser when not in use.
- Avoid using extension wallets on shared, rooted, or compromised devices.
- Consider using a dedicated mobile device for wallet usage.
