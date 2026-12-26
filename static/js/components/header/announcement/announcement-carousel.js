document.addEventListener("DOMContentLoaded", () => {
    const carousel = document.querySelector(
        "[data-announcement-carousel]"
    );

    if (!carousel) {
        return;
    }

    const slides = Array.from(
        carousel.querySelectorAll("[data-announcement-slide]")
    );

    const actions = Array.from(
        carousel.querySelectorAll("[data-announcement-action]")
    );

    if (slides.length <= 1) {
        return;
    }

    // Configuration
    const rotationInterval = 6000;
    const transitionDuration = 1000;
    const transitionDistance = 32;

    const reducedMotionQuery = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    let currentIndex = 0;
    let rotationTimer = null;
    let isPaused = false;
    let isTransitioning = false;

    // Update accessibility and visibility.
    const setElementState = (element, isActive) => {
        element.setAttribute(
            "aria-hidden",
            String(!isActive)
        );

        element.inert = !isActive;

        element.style.visibility = isActive
            ? "visible"
            : "hidden";

        element.style.opacity = isActive ? "1" : "0";
    };

    const setAnnouncementState = (index) => {
        slides.forEach((slide, slideIndex) => {
            setElementState(
                slide,
                slideIndex === index
            );
        });

        actions.forEach((action, actionIndex) => {
            setElementState(
                action,
                actionIndex === index
            );
        });

        currentIndex = index;
    };

    // Animate a single element horizontally.
    const animateElement = async (
        element,
        keyframes,
        duration
    ) => {
        if (!element) {
            return;
        }

        if (
            reducedMotionQuery.matches ||
            typeof element.animate !== "function"
        ) {
            return;
        }

        const animation = element.animate(
            keyframes,
            {
                duration,
                easing: "ease-in-out",
                fill: "forwards",
            }
        );

        try {
            await animation.finished;
        } catch {
            // Animation was interrupted.
        }

        animation.cancel();
    };

    // Change to the next announcement.
    const showAnnouncement = async (nextIndex) => {
        if (
            isTransitioning ||
            nextIndex === currentIndex
        ) {
            return;
        }

        isTransitioning = true;

        const previousIndex = currentIndex;

        const previousElements = [
            slides[previousIndex],
            actions[previousIndex],
        ];

        const nextElements = [
            slides[nextIndex],
            actions[nextIndex],
        ];

        // Make the incoming announcement available.
        nextElements.forEach((element) => {
            if (!element) {
                return;
            }

            element.style.visibility = "visible";
            element.style.opacity = "0";
        });

        // Update accessibility for the incoming elements.
        nextElements.forEach((element) => {
            if (!element) {
                return;
            }

            element.setAttribute("aria-hidden", "false");
            element.inert = false;
        });

        if (reducedMotionQuery.matches) {
            previousElements.forEach((element) => {
                if (element) {
                    setElementState(element, false);
                }
            });

            nextElements.forEach((element) => {
                if (element) {
                    setElementState(element, true);
                }
            });
        } else {
            const outgoingAnimations = previousElements.map(
                (element) =>
                    animateElement(
                        element,
                        [
                            {
                                opacity: 1,
                                transform: "translateX(0)",
                            },
                            {
                                opacity: 0,
                                transform: `translateX(-${transitionDistance}px)`,
                            },
                        ],
                        transitionDuration
                    )
            );

            const incomingAnimations = nextElements.map(
                (element) =>
                    animateElement(
                        element,
                        [
                            {
                                opacity: 0,
                                transform: `translateX(${transitionDistance}px)`,
                            },
                            {
                                opacity: 1,
                                transform: "translateX(0)",
                            },
                        ],
                        transitionDuration
                    )
            );

            await Promise.all([
                ...outgoingAnimations,
                ...incomingAnimations,
            ]);

            previousElements.forEach((element) => {
                if (element) {
                    setElementState(element, false);
                }
            });

            nextElements.forEach((element) => {
                if (element) {
                    setElementState(element, true);
                }
            });
        }

        currentIndex = nextIndex;
        isTransitioning = false;
    };

    const nextAnnouncement = () => {
        const nextIndex = (currentIndex + 1) % slides.length;

        showAnnouncement(nextIndex);
    };

    // Stop automatic rotation.
    const stopRotation = () => {
        if (rotationTimer !== null) {
            window.clearInterval(rotationTimer);
            rotationTimer = null;
        }
    };

    // Start automatic rotation.
    const startRotation = () => {
        stopRotation();

        if (
            isPaused ||
            document.hidden ||
            reducedMotionQuery.matches ||
            isTransitioning
        ) {
            return;
        }

        rotationTimer = window.setInterval(
            nextAnnouncement,
            rotationInterval
        );
    };

    // Pause when the user interacts.
    const pauseRotation = () => {
        isPaused = true;
        stopRotation();
    };

    const resumeRotation = () => {
        isPaused = false;
        startRotation();
    };

    // Mouse interaction.
    carousel.addEventListener(
        "mouseenter",
        pauseRotation
    );

    carousel.addEventListener(
        "mouseleave",
        resumeRotation
    );

    // Keyboard interaction.
    carousel.addEventListener(
        "focusin",
        pauseRotation
    );

    carousel.addEventListener("focusout", (event) => {
        if (!carousel.contains(event.relatedTarget)) {
            resumeRotation();
        }
    });

    // Browser tab visibility.
    document.addEventListener("visibilitychange", () => {
        if (document.hidden) {
            stopRotation();
        } else {
            startRotation();
        }
    });

    // Reduced motion preference.
    reducedMotionQuery.addEventListener(
        "change",
        startRotation
    );

    // Initialize.
    setAnnouncementState(0);
    startRotation();
});