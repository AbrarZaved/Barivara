/**
 * Chat Page JavaScript
 * Handles chat message scrolling and auto-refresh functionality
 */

// Auto scroll to bottom of chat
document.addEventListener("DOMContentLoaded", function () {
  const chatMessages = document.getElementById("chat-messages");
  if (chatMessages) {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }
});

// Auto refresh chat messages (optional)
// Uncomment to enable auto-refresh every 30 seconds
// setInterval(function() {
//   location.reload();
// }, 30000);
