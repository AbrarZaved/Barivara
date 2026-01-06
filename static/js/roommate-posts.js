/**
 * Roommate Posts JavaScript
 * Handles filtering, modals, and interactions for roommate finder
 */

// Contact Modal Functions
function showContactModal(phone, name, title) {
  const modal = document.getElementById("contactModal");
  const modalContent = document.getElementById("contactModalContent");

  if (!modal || !modalContent) return;

  // Build modal content
  modalContent.innerHTML = `
    <div class="space-y-4">
      <div class="flex items-center space-x-3 pb-4 border-b border-gray-200">
        <div class="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center">
          <span class="text-purple-600 font-semibold text-lg">${name
            .charAt(0)
            .toUpperCase()}</span>
        </div>
        <div>
          <p class="font-semibold text-gray-900">${name}</p>
          <p class="text-sm text-gray-600">${title}</p>
        </div>
      </div>

      <div class="bg-gray-50 rounded-lg p-4">
        <p class="text-sm text-gray-600 mb-2">Contact Number:</p>
        <div class="flex items-center justify-between">
          <p class="text-2xl font-bold text-gray-900">${phone}</p>
          <button onclick="copyToClipboard('${phone}')" 
                  class="text-blue-600 hover:text-blue-800 text-sm font-medium">
            📋 Copy
          </button>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-3">
        <a href="tel:${phone}" 
           class="flex items-center justify-center space-x-2 bg-green-600 text-white px-4 py-3 rounded-lg hover:bg-green-700 transition">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z"></path>
          </svg>
          <span>Call Now</span>
        </a>
        <a href="sms:${phone}" 
           class="flex items-center justify-center space-x-2 bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"></path>
          </svg>
          <span>Send SMS</span>
        </a>
      </div>

      <div class="bg-blue-50 border border-blue-200 rounded-lg p-3">
        <p class="text-xs text-blue-800">
          <strong>💡 Tip:</strong> Always verify the property and discuss all details before making any commitment or payment.
        </p>
      </div>
    </div>
  `;

  // Show modal
  modal.classList.remove("hidden");

  // Add click outside to close
  modal.addEventListener("click", function (e) {
    if (e.target === modal) {
      closeContactModal();
    }
  });
}

function closeContactModal() {
  const modal = document.getElementById("contactModal");
  if (modal) {
    modal.classList.add("hidden");
  }
}

// Copy to clipboard function
function copyToClipboard(text) {
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard
      .writeText(text)
      .then(() => {
        showToast("Phone number copied to clipboard!", "success");
      })
      .catch((err) => {
        console.error("Failed to copy:", err);
        fallbackCopyTextToClipboard(text);
      });
  } else {
    fallbackCopyTextToClipboard(text);
  }
}

// Fallback copy function for older browsers
function fallbackCopyTextToClipboard(text) {
  const textArea = document.createElement("textarea");
  textArea.value = text;
  textArea.style.position = "fixed";
  textArea.style.top = "-9999px";
  textArea.style.left = "-9999px";
  document.body.appendChild(textArea);
  textArea.focus();
  textArea.select();

  try {
    const successful = document.execCommand("copy");
    if (successful) {
      showToast("Phone number copied to clipboard!", "success");
    } else {
      showToast("Failed to copy phone number", "error");
    }
  } catch (err) {
    console.error("Fallback: Could not copy text:", err);
    showToast("Failed to copy phone number", "error");
  }

  document.body.removeChild(textArea);
}

// Toast notification function
function showToast(message, type = "success") {
  const toast = document.createElement("div");
  toast.className = `fixed bottom-4 right-4 px-6 py-3 rounded-lg shadow-lg z-50 transform transition-all duration-300 ${
    type === "success"
      ? "bg-green-600 text-white"
      : type === "error"
      ? "bg-red-600 text-white"
      : "bg-blue-600 text-white"
  }`;
  toast.textContent = message;
  toast.style.opacity = "0";
  toast.style.transform = "translateY(20px)";

  document.body.appendChild(toast);

  // Animate in
  setTimeout(() => {
    toast.style.opacity = "1";
    toast.style.transform = "translateY(0)";
  }, 10);

  // Animate out and remove
  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(20px)";
    setTimeout(() => {
      if (toast.parentNode) {
        toast.parentNode.removeChild(toast);
      }
    }, 300);
  }, 3000);
}

// Filter form auto-submit on change
document.addEventListener("DOMContentLoaded", function () {
  const filterForm = document.getElementById("filterForm");

  if (filterForm) {
    const selects = filterForm.querySelectorAll("select");

    // Auto-submit on select change
    selects.forEach((select) => {
      select.addEventListener("change", function () {
        filterForm.submit();
      });
    });
  }

  // Close modal on Escape key
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      closeContactModal();
    }
  });

  // Add smooth scroll behavior
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", function (e) {
      e.preventDefault();
      const target = document.querySelector(this.getAttribute("href"));
      if (target) {
        target.scrollIntoView({
          behavior: "smooth",
          block: "start",
        });
      }
    });
  });
});

// Confirm delete action
function confirmDelete(postTitle) {
  return confirm(
    `Are you sure you want to delete the post "${postTitle}"?\n\nThis action cannot be undone.`
  );
}

// Form validation for create/edit forms
function validateRoommateForm(form) {
  const title = form.querySelector('[name="title"]');
  const description = form.querySelector('[name="description"]');
  const rentShare = form.querySelector('[name="rent_share"]');
  const phone = form.querySelector('[name="contact_phone"]');

  let isValid = true;
  let errorMessage = "";

  // Validate title
  if (title && title.value.trim().length < 10) {
    isValid = false;
    errorMessage += "• Title must be at least 10 characters long\n";
  }

  // Validate description
  if (description && description.value.trim().length < 50) {
    isValid = false;
    errorMessage += "• Description must be at least 50 characters long\n";
  }

  // Validate rent share
  if (
    rentShare &&
    (parseFloat(rentShare.value) <= 0 || isNaN(parseFloat(rentShare.value)))
  ) {
    isValid = false;
    errorMessage += "• Rent share must be a positive number\n";
  }

  // Validate phone number (Bangladesh format)
  if (phone && phone.value.trim()) {
    const phonePattern = /^(\+?880|0)?1[3-9]\d{8}$/;
    if (!phonePattern.test(phone.value.replace(/[\s-]/g, ""))) {
      isValid = false;
      errorMessage += "• Please enter a valid Bangladesh phone number\n";
    }
  }

  if (!isValid) {
    alert("Please fix the following errors:\n\n" + errorMessage);
  }

  return isValid;
}

// Initialize form validation
document.addEventListener("DOMContentLoaded", function () {
  const roommateForm = document.querySelector('form[action*="roommate"]');

  if (
    roommateForm &&
    (roommateForm.action.includes("create") ||
      roommateForm.action.includes("edit"))
  ) {
    roommateForm.addEventListener("submit", function (e) {
      if (!validateRoommateForm(this)) {
        e.preventDefault();
      }
    });
  }
});

// Make functions globally available
window.showContactModal = showContactModal;
window.closeContactModal = closeContactModal;
window.copyToClipboard = copyToClipboard;
window.showToast = showToast;
window.confirmDelete = confirmDelete;
