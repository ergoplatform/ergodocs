function collapseActiveSectionIndexNav() {
  const normalize = (href) => {
    try {
      const url = new URL(href, window.location.origin);
      return url.pathname.replace(/\/index\.html$/, "/").replace(/\/$/, "");
    } catch (_) {
      return "";
    }
  };

  const current = normalize(window.location.href);
  document.querySelectorAll(".md-nav__container > a.md-nav__link--active[href]").forEach((link) => {
    if (normalize(link.href) !== current) return;
    const container = link.closest(".md-nav__container");
    const sectionItem = container && container.closest(".md-nav__item");
    const childNav = sectionItem && sectionItem.querySelector(":scope > .md-nav");
    if (!childNav) return;

    childNav.querySelectorAll(":scope > .md-nav__list > .md-nav__item > .md-nav__toggle").forEach((toggle) => {
      if (!toggle.checked) return;
      toggle.checked = false;
      const nested = toggle.closest(".md-nav__item")?.querySelector(":scope > .md-nav");
      if (nested) nested.setAttribute("aria-expanded", "false");
    });
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", collapseActiveSectionIndexNav);
} else {
  collapseActiveSectionIndexNav();
}

// Leave the ordinary link usable without JS or native dialog support.
// Chatbase runs inside its own frame only after the reader opens chat.
const chatLink = document.getElementById("docs-chat-link");
const headerTitle = document.querySelector(".md-header__inner .md-header__title");
if (chatLink && headerTitle) {
  chatLink.classList.add("md-header__button");
  headerTitle.after(chatLink);
}
const chatDialog = document.getElementById("docs-chat");
if (chatLink && chatDialog && typeof chatDialog.showModal === "function") {
  const frame = chatDialog.querySelector("iframe");
  chatLink.setAttribute("aria-haspopup", "dialog");
  chatLink.addEventListener("click", (event) => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (!frame.hasAttribute("src")) frame.src = chatLink.href;
    chatDialog.showModal();
  });
  chatDialog.addEventListener("close", () => {
    if (!chatDialog.open) frame.removeAttribute("src");
  });
}
