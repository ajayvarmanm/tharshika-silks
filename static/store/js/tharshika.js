
document.addEventListener("DOMContentLoaded", () => {

    document.body.classList.add("js-ready");

    // =====================================
    // PAGE LOADER
    // =====================================

    const markPageLoaded = () => {
        setTimeout(() => {
            document.body.classList.add("loaded");
        }, 350);
    };

    if (document.readyState === "complete") {
        markPageLoaded();
    } else {
        window.addEventListener("load", markPageLoaded, { once: true });
    }


    // =====================================
    // MOBILE NAVIGATION
    // =====================================

    const navToggle = document.getElementById("navToggle");
    const navLinks = document.getElementById("navLinks");

    if (navToggle && navLinks) {

        navToggle.addEventListener("click", () => {

            const open = navLinks.classList.toggle("open");

            navToggle.setAttribute("aria-expanded", String(open));

        });

        navLinks.querySelectorAll("a").forEach(link => {

            link.addEventListener("click", () => {

                navLinks.classList.remove("open");
                navToggle.setAttribute("aria-expanded", "false");

            });

        });

    }


    // =====================================
    // BACK TO TOP
    // =====================================

    const backTop = document.getElementById("backTop");

    window.addEventListener("scroll", () => {

        if (backTop) {
            backTop.classList.toggle("show", window.scrollY > 600);
        }

    }, { passive: true });

    if (backTop) {

        backTop.addEventListener("click", () => {

            window.scrollTo({
                top: 0,
                behavior: "smooth"
            });

        });

    }


    // =====================================
    // GSAP ANIMATIONS
    // =====================================

    if (window.gsap && window.ScrollTrigger) {

        gsap.registerPlugin(ScrollTrigger);

        // =====================================
        // COLLECTIONS HERO ENTRANCE
        // =====================================

        const collectionsHero = document.querySelector(".collections-hero");

        if (collectionsHero) {

            const timeline = gsap.timeline({
                defaults: {
                    ease: "power3.out"
                }
            });

            timeline
                .from(".collections-hero-label", {
                    opacity: 0,
                    x: -35,
                    duration: 0.7
                })
                .from(".collections-tamil", {
                    opacity: 0,
                    y: 25,
                    duration: 0.8
                }, "-=0.4")
                .from(".collections-hero-content h1", {
                    opacity: 0,
                    y: 45,
                    duration: 1.1
                }, "-=0.45")
                .from(".collections-hero-description", {
                    opacity: 0,
                    y: 20,
                    duration: 0.8
                }, "-=0.6")
                .from(".collections-hero-actions a", {
                    opacity: 0,
                    y: 20,
                    stagger: 0.15,
                    duration: 0.7
                }, "-=0.45")
                .from(".collections-hero-signature", {
                    opacity: 0,
                    x: -20,
                    duration: 0.7
                }, "-=0.3");

            timeline.from(
                ".collections-hero-visual",
                {
                    opacity: 0,
                    x: 45,
                    duration: 1.2,
                    ease: "power2.out"
                },
                0.2
            );

        }


        // =====================================
        // HOME PAGE HERO ANIMATIONS
        // =====================================

        const homeHero = document.querySelector(".hero");

        if (homeHero) {

            gsap.from(".hero-eyebrow", {
                opacity: 0,
                y: 20,
                duration: 0.8,
                delay: 0.25,
                ease: "power3.out"
            });

            gsap.from(".hero-title", {
                opacity: 0,
                y: 45,
                duration: 1.05,
                delay: 0.4,
                ease: "power4.out"
            });

            gsap.from(".tamil-display", {
                opacity: 0,
                y: 25,
                duration: 0.8,
                delay: 0.35,
                ease: "power3.out"
            });

            gsap.from(".hero-description", {
                opacity: 0,
                y: 20,
                duration: 0.8,
                delay: 0.7,
                ease: "power3.out"
            });

            gsap.from(".hero-actions", {
                opacity: 0,
                y: 20,
                duration: 0.8,
                delay: 0.85,
                ease: "power3.out"
            });

            gsap.from(".hero-frame", {
                opacity: 0,
                scale: 0.94,
                y: 35,
                duration: 1.15,
                delay: 0.35,
                ease: "power4.out"
            });

            gsap.from(".hero-seal", {
                opacity: 0,
                scale: 0.7,
                rotation: 18,
                duration: 0.8,
                delay: 1,
                ease: "back.out(1.7)"
            });

            // Home hero image parallax
            const heroImage = homeHero.querySelector(".hero-image");

            if (heroImage) {

                gsap.to(heroImage, {
                    yPercent: 3,
                    scale: 1.03,
                    ease: "none",
                    scrollTrigger: {
                        trigger: homeHero,
                        start: "top top",
                        end: "bottom top",
                        scrub: true
                    }
                });

            }

        }


        // =====================================
        // COMMON SCROLL REVEAL
        // =====================================

        gsap.utils.toArray(".reveal").forEach(element => {

            gsap.fromTo(
                element,
                {
                    opacity: 0,
                    y: 32
                },
                {
                    opacity: 1,
                    y: 0,
                    duration: 0.8,
                    ease: "power3.out",
                    scrollTrigger: {
                        trigger: element,
                        start: "top 88%",
                        once: true
                    }
                }
            );

        });

    } else {

        // GSAP unavailable fallback
        document.querySelectorAll(".reveal").forEach(element => {

            element.style.opacity = "1";
            element.style.transform = "none";

        });

    }


    // =====================================
    // WHATSAPP WELCOME POPUP
    // =====================================

    const whatsappPopup = document.getElementById("whatsappPopup");
    const closeWhatsapp = document.getElementById("closeWhatsapp");

    if (whatsappPopup) {

        const popupTimer = setTimeout(() => {

            whatsappPopup.classList.add("show");

        }, 2000);

        if (closeWhatsapp) {

            closeWhatsapp.addEventListener("click", () => {

                whatsappPopup.classList.remove("show");
                clearTimeout(popupTimer);

            });

        }

    }


    // =====================================
    // COLLECTIONS HERO SLIDESHOW
    // =====================================

    const collectionSlider = document.querySelector(".collections-slider");

    if (collectionSlider) {

        const slides = collectionSlider.querySelectorAll(
            ".collections-hero-image"
        );

        const indicators = collectionSlider.querySelectorAll(
            ".collections-slide-indicators span"
        );

        let currentSlide = 0;

        if (slides.length > 1) {

            setInterval(() => {

                slides[currentSlide].classList.remove("active");

                if (indicators[currentSlide]) {
                    indicators[currentSlide].classList.remove("active");
                }

                currentSlide = (currentSlide + 1) % slides.length;

                slides[currentSlide].classList.add("active");

                if (indicators[currentSlide]) {
                    indicators[currentSlide].classList.add("active");
                }

            }, 5000);

        }

    }


    // =====================================
    // OFFERS HERO AUTOMATIC SLIDESHOW
    // =====================================

    const offersSlider = document.getElementById("offersHeroSlider");

    if (offersSlider) {

        const offerSlides = Array.from(
            offersSlider.querySelectorAll(".offers-hero-slide")
        );

        const indicatorsContainer = document.getElementById(
            "offersSliderIndicators"
        );

        if (offerSlides.length > 0 && indicatorsContainer) {

            let currentOfferSlide = 0;
            let offerTimer = null;

            const reducedMotion = window.matchMedia(
                "(prefers-reduced-motion: reduce)"
            ).matches;

            // Generate indicators dynamically
            indicatorsContainer.innerHTML = "";

            offerSlides.forEach((slide, index) => {

                const indicator = document.createElement("span");

                indicator.classList.toggle("active", index === 0);

                indicator.setAttribute("aria-hidden", "true");

                indicatorsContainer.appendChild(indicator);

            });

            const offerIndicators = indicatorsContainer.querySelectorAll("span");

            // Ensure first slide is active
            offerSlides.forEach((slide, index) => {

                slide.classList.toggle("active", index === 0);

            });

            // Change slide
            const showNextOffer = () => {

                offerSlides[currentOfferSlide].classList.remove("active");

                offerIndicators[currentOfferSlide].classList.remove("active");

                currentOfferSlide = (
                    currentOfferSlide + 1
                ) % offerSlides.length;

                offerSlides[currentOfferSlide].classList.add("active");

                offerIndicators[currentOfferSlide].classList.add("active");

            };

            // Start slideshow only when multiple images exist
            if (offerSlides.length > 1 && !reducedMotion) {

                offerTimer = setInterval(showNextOffer, 5000);

            }

            // Pause when browser tab is hidden
            document.addEventListener("visibilitychange", () => {

                if (document.hidden) {

                    clearInterval(offerTimer);
                    offerTimer = null;

                } else if (
                    offerSlides.length > 1 &&
                    !reducedMotion &&
                    !offerTimer
                ) {

                    offerTimer = setInterval(showNextOffer, 5000);

                }

            });

        }

    }

});

/* =========================================
   THARSHIKA SILKS - GIFT REVEAL INTERACTION
========================================= */

document.addEventListener("DOMContentLoaded", function () {

    const giftCards = document.querySelectorAll("[data-offer-card]");

    giftCards.forEach(function (card) {

        const openButton = card.querySelector(".gift-closed");
        const closeButton = card.querySelector(".gift-close");
        const revealedContent = card.querySelector(".gift-revealed");

        if (!openButton || !closeButton || !revealedContent) {
            return;
        }

        // Open gift
        openButton.addEventListener("click", function () {

            card.classList.add("is-open");

            openButton.setAttribute("aria-expanded", "true");
            revealedContent.setAttribute("aria-hidden", "false");

        });

        // Close gift
        closeButton.addEventListener("click", function () {

            card.classList.remove("is-open");

            openButton.setAttribute("aria-expanded", "false");
            revealedContent.setAttribute("aria-hidden", "true");

            openButton.focus();

        });

    });

});
