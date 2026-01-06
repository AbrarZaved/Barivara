/* Student Corner JavaScript Functions */

function scrollContainer(id, direction) {
  const container = document.getElementById(id);
  const scrollAmount = 300;
  container.scrollBy({
    left: direction * scrollAmount,
    behavior: "smooth",
  });
}

// Enhanced scroll functionality for student page
function initializeStudentScrollers() {
  document.addEventListener("DOMContentLoaded", function () {
    const scrollContainers = document.querySelectorAll(".scroll-container");

    scrollContainers.forEach((container) => {
      // Add mouse wheel horizontal scrolling
      container.addEventListener("wheel", function (e) {
        if (e.deltaY !== 0) {
          e.preventDefault();
          container.scrollLeft += e.deltaY;
        }
      });
    });

    // Update button visibility based on scroll position
    function updateScrollButtons() {
      scrollContainers.forEach((container) => {
        const containerRect = container.getBoundingClientRect();
        const parentSection = container.closest("section");
        if (!parentSection) return;

        const leftBtn = parentSection.querySelector(
          ".scroll-button:first-of-type"
        );
        const rightBtn = parentSection.querySelector(
          ".scroll-button:last-of-type"
        );

        if (leftBtn && rightBtn) {
          // Show/hide left button
          leftBtn.style.opacity = container.scrollLeft > 0 ? "0.9" : "0.3";
          leftBtn.style.pointerEvents =
            container.scrollLeft > 0 ? "auto" : "none";

          // Show/hide right button
          const isAtEnd =
            container.scrollLeft + container.clientWidth >=
            container.scrollWidth - 1;
          rightBtn.style.opacity = isAtEnd ? "0.3" : "0.9";
          rightBtn.style.pointerEvents = isAtEnd ? "none" : "auto";
        }
      });
    }

    // Initial button state update
    setTimeout(updateScrollButtons, 100);

    // Update on scroll
    scrollContainers.forEach((container) => {
      container.addEventListener("scroll", updateScrollButtons);
    });

    // Update on window resize
    window.addEventListener("resize", updateScrollButtons);
  });
}

// Initialize when DOM is ready
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initializeStudentScrollers);
} else {
  initializeStudentScrollers();
}
