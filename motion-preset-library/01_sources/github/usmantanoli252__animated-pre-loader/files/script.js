gsap.from(".name span", {
    y: 300,                // comes from bottom
    x: () => gsap.utils.random(-200, 200), // random left-right
    rotation: () => gsap.utils.random(-180, 180),
    opacity: 0,
    duration: 1.5,
    stagger: 0.25,        // one by one
    ease: "back.out(1.7)"
});