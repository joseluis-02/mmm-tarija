/**
 * Mobile navigation menu.
 *
 * Handles menu visibility, keyboard accessibility,
 * focus management and background scroll locking.
 */

document.addEventListener("DOMContentLoaded", () => {
    const menuPanel = document.querySelector("[data-menu-panel]");
    const menuOverlay = document.querySelector("[data-menu-overlay]");
    const openButton = document.querySelector("[data-menu-open]");
    const closeButton = document.querySelector("[data-menu-close]");

    if (!menuPanel || !menuOverlay || !openButton || !closeButton) {
        return;
    }

    const desktopMediaQuery = window.matchMedia("(min-width: 1024px)");

    const transitionDuration = 300;

    let isOpen = false;
    let closeTimeout = null;
    let previousOverflow = "";

    const focusableSelector = [
        "a[href]",
        "button:not([disabled])",
        "input:not([disabled])",
        "select:not([disabled])",
        "textarea:not([disabled])",
        "[tabindex]:not([tabindex='-1'])",
    ].join(",");

    /**
     * Returns the focusable elements inside the menu.
     */
    function getFocusableElements() {
        return [...menuPanel.querySelectorAll(focusableSelector)]
            .filter((element) => {
                return element.getClientRects().length > 0;
            });
    }

    /**
     * Opens the mobile menu.
     */
    function openMenu() {
        if (isOpen || desktopMediaQuery.matches) {
            return;
        }

        isOpen = true;

        if (closeTimeout) {
            clearTimeout(closeTimeout);
            closeTimeout = null;
        }

        previousOverflow = document.body.style.overflow;

        document.body.style.overflow = "hidden";

        menuPanel.inert = false;
        menuPanel.setAttribute("aria-hidden", "false");

        menuOverlay.classList.remove(
            "invisible",
            "pointer-events-none",
            "opacity-0"
        );

        menuOverlay.classList.add("opacity-100");

        menuPanel.classList.remove(
            "invisible",
            "translate-x-full"
        );

        menuPanel.classList.add("translate-x-0");

        openButton.setAttribute("aria-expanded", "true");

        requestAnimationFrame(() => {
            closeButton.focus();
        });
    }

    /**
     * Closes the mobile menu.
     */
    function closeMenu({ restoreFocus = true } = {}) {
        if (!isOpen) {
            return;
        }

        isOpen = false;

        menuPanel.classList.remove("translate-x-0");
        menuPanel.classList.add("translate-x-full");

        menuOverlay.classList.remove("opacity-100");

        menuOverlay.classList.add(
            "opacity-0",
            "pointer-events-none"
        );

        openButton.setAttribute("aria-expanded", "false");

        document.body.style.overflow = previousOverflow;

        if (closeTimeout) {
            clearTimeout(closeTimeout);
        }

        const prefersReducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;

        const finishClosing = () => {
            if (isOpen) {
                return;
            }

            menuPanel.classList.add("invisible");
            menuOverlay.classList.add("invisible");

            menuPanel.inert = true;
            menuPanel.setAttribute("aria-hidden", "true");

            if (restoreFocus && !desktopMediaQuery.matches) {
                openButton.focus();
            }
        };

        if (prefersReducedMotion) {
            finishClosing();
        } else {
            closeTimeout = window.setTimeout(
                finishClosing,
                transitionDuration
            );
        }
    }

    /**
     * Handles keyboard navigation and focus trapping.
     */
    function handleKeydown(event) {
        if (!isOpen) {
            return;
        }

        if (event.key === "Escape") {
            event.preventDefault();
            closeMenu();
            return;
        }

        if (event.key !== "Tab") {
            return;
        }

        const focusableElements = getFocusableElements();

        if (focusableElements.length === 0) {
            event.preventDefault();
            closeButton.focus();
            return;
        }

        const firstElement = focusableElements[0];
        const lastElement = focusableElements.at(-1);

        if (event.shiftKey && document.activeElement === firstElement) {
            event.preventDefault();
            lastElement.focus();
        } else if (
            !event.shiftKey &&
            document.activeElement === lastElement
        ) {
            event.preventDefault();
            firstElement.focus();
        }
    }

    /**
     * Closes the menu when navigating to another page.
     */
    function handleNavigation() {
        closeMenu({ restoreFocus: false });
    }

    /**
     * Event listeners.
     */
    openButton.addEventListener("click", openMenu);

    closeButton.addEventListener("click", () => {
        closeMenu();
    });

    menuOverlay.addEventListener("click", () => {
        closeMenu();
    });

    menuPanel.querySelectorAll("a[href]").forEach((link) => {
        link.addEventListener("click", handleNavigation);
    });

    document.addEventListener("keydown", handleKeydown);

    /**
     * Closes the menu when switching to desktop.
     */
    desktopMediaQuery.addEventListener("change", (event) => {
        if (event.matches) {
            closeMenu({ restoreFocus: false });
        }
    });
});