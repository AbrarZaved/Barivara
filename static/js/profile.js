/**
 * Profile Page JavaScript
 * Handles profile tabs, notifications, and user interactions
 */

// Alpine.js component for profile tabs
function profileApp() {
  return {
    activeTab: "profile",
    unreadNotifications: [],

    init() {
      // Collect unread notification IDs when notifications tab is opened
      this.$watch("activeTab", (value) => {
        if (value === "notifications") {
          this.markNotificationsAsRead();
        }
      });
    },

    markNotificationsAsRead() {
      // Collect all unread notification IDs from the page
      const unreadNotificationElements = document.querySelectorAll(
        '[data-notification-id][data-is-read="false"]'
      );

      if (unreadNotificationElements.length === 0) {
        return; // No unread notifications
      }

      const notificationIds = Array.from(unreadNotificationElements).map((el) =>
        el.getAttribute("data-notification-id")
      );

      console.log("Marking notifications as read:", notificationIds);

      // Build form data
      const formData = new FormData();
      notificationIds.forEach((id) => {
        formData.append("notification_ids[]", id);
      });

      // Send AJAX request to mark notifications as read
      fetch("/notifications/mark-read", {
        method: "POST",
        headers: {
          "X-CSRFToken": this.getCsrfToken(),
        },
        body: formData,
      })
        .then((response) => {
          console.log("Response status:", response.status);
          if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
          }
          return response.json();
        })
        .then((data) => {
          console.log("Response data:", data);
          if (data.status === "success") {
            // Update UI - remove "New" badges and unread styling
            unreadNotificationElements.forEach((el) => {
              el.setAttribute("data-is-read", "true");
              el.classList.remove("bg-blue-50", "border-blue-200");

              // Remove "New" badge
              const newBadge = el.querySelector(".bg-red-500");
              if (newBadge && newBadge.textContent.trim() === "New") {
                newBadge.remove();
              }
            });

            // Update notification count badge in sidebar
            const notificationBadge = document.querySelector(
              "button[\\@click=\"activeTab = 'notifications'\"] .bg-red-500"
            );
            if (notificationBadge) {
              notificationBadge.remove();
            }

            // Update notification count in header
            const headerNotificationCount = document.querySelector(
              "section[x-show*='notifications'] h1 .bg-red-500"
            );
            if (headerNotificationCount) {
              headerNotificationCount.remove();
            }

            console.log(data.message);
          }
        })
        .catch((error) => {
          console.error("Error marking notifications as read:", error);
        });
    },

    getCsrfToken() {
      const tokenElement = document.querySelector(
        '[name="csrfmiddlewaretoken"]'
      );
      if (tokenElement) {
        return tokenElement.value;
      }

      // Try to get from cookie
      const cookieValue = document.cookie
        .split("; ")
        .find((row) => row.startsWith("csrftoken="));
      return cookieValue ? cookieValue.split("=")[1] : "";
    },
  };
}

// Chat message scrolling
document.addEventListener("DOMContentLoaded", function () {
  console.log("loaded")
  const chatMessages = document.querySelector(".chat-messages");
  if (chatMessages) {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }
});
