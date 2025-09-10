# Web Widget Integration

This directory contains instructions for integrating the wellbeing check-in bot into web applications.

## Overview

The bot can be integrated into web applications through:

1. **REST API**: Direct HTTP calls to the Rasa webhook
2. **Web Widget**: Custom JavaScript widget for embedding
3. **Chat Interface**: Full-featured chat component

## REST API Integration

### Basic Integration

```javascript
// Send message to bot
async function sendMessage(message, senderId = "web_user") {
  const response = await fetch("http://localhost:5005/webhooks/rest/webhook", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      sender: senderId,
      message: message,
    }),
  });

  return await response.json();
}

// Example usage
sendMessage("hi").then((responses) => {
  responses.forEach((response) => {
    console.log(response.text);
  });
});
```

### Web Widget Example

```html
<!DOCTYPE html>
<html>
  <head>
    <title>Wellbeing Check-in Widget</title>
    <style>
      .chat-widget {
        position: fixed;
        bottom: 20px;
        right: 20px;
        width: 350px;
        height: 500px;
        border: 1px solid #ccc;
        border-radius: 10px;
        background: white;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        display: flex;
        flex-direction: column;
      }

      .chat-header {
        background: #4caf50;
        color: white;
        padding: 15px;
        border-radius: 10px 10px 0 0;
        font-weight: bold;
      }

      .chat-messages {
        flex: 1;
        padding: 15px;
        overflow-y: auto;
        background: #f9f9f9;
      }

      .message {
        margin: 10px 0;
        padding: 10px;
        border-radius: 10px;
        max-width: 80%;
      }

      .user-message {
        background: #4caf50;
        color: white;
        margin-left: auto;
      }

      .bot-message {
        background: white;
        border: 1px solid #ddd;
      }

      .chat-input {
        padding: 15px;
        border-top: 1px solid #ddd;
        display: flex;
      }

      .chat-input input {
        flex: 1;
        padding: 10px;
        border: 1px solid #ddd;
        border-radius: 20px;
        outline: none;
      }

      .chat-input button {
        margin-left: 10px;
        padding: 10px 20px;
        background: #4caf50;
        color: white;
        border: none;
        border-radius: 20px;
        cursor: pointer;
      }
    </style>
  </head>
  <body>
    <div class="chat-widget">
      <div class="chat-header">Wellbeing Check-in</div>
      <div class="chat-messages" id="messages">
        <div class="message bot-message">
          Hi! I'm your wellbeing check-in buddy. How are you feeling today?
        </div>
      </div>
      <div class="chat-input">
        <input
          type="text"
          id="messageInput"
          placeholder="Type your message..."
        />
        <button onclick="sendMessage()">Send</button>
      </div>
    </div>

    <script>
      const BOT_URL = "http://localhost:5005/webhooks/rest/webhook";
      const SENDER_ID = "web_user_" + Math.random().toString(36).substr(2, 9);

      function addMessage(text, isUser = false) {
        const messagesDiv = document.getElementById("messages");
        const messageDiv = document.createElement("div");
        messageDiv.className = `message ${
          isUser ? "user-message" : "bot-message"
        }`;
        messageDiv.textContent = text;
        messagesDiv.appendChild(messageDiv);
        messagesDiv.scrollTop = messagesDiv.scrollHeight;
      }

      async function sendMessage() {
        const input = document.getElementById("messageInput");
        const message = input.value.trim();

        if (!message) return;

        // Add user message
        addMessage(message, true);
        input.value = "";

        try {
          const response = await fetch(BOT_URL, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              sender: SENDER_ID,
              message: message,
            }),
          });

          const responses = await response.json();

          // Add bot responses
          responses.forEach((response) => {
            if (response.text) {
              addMessage(response.text);
            }
          });
        } catch (error) {
          addMessage(
            "Sorry, I'm having trouble connecting right now. Please try again later."
          );
          console.error("Error:", error);
        }
      }

      // Send message on Enter key
      document
        .getElementById("messageInput")
        .addEventListener("keypress", function (e) {
          if (e.key === "Enter") {
            sendMessage();
          }
        });
    </script>
  </body>
</html>
```

## Security Considerations

### CORS Configuration

Ensure your Rasa server allows requests from your domain:

```yaml
# In rasa/credentials.yml
rest:
  cors_origins:
    - "https://yourdomain.com"
    - "http://localhost:3000" # For development
```

### Authentication

For production use, implement proper authentication:

```javascript
// Add authentication headers
const headers = {
  "Content-Type": "application/json",
  Authorization: "Bearer " + getAuthToken(),
};
```

### Rate Limiting

Implement client-side rate limiting to prevent abuse:

```javascript
let lastMessageTime = 0;
const MESSAGE_COOLDOWN = 1000; // 1 second

function canSendMessage() {
  const now = Date.now();
  if (now - lastMessageTime < MESSAGE_COOLDOWN) {
    return false;
  }
  lastMessageTime = now;
  return true;
}
```

## Customization

### Styling

Customize the widget appearance by modifying the CSS:

```css
.chat-widget {
  /* Custom colors, fonts, animations */
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  font-family: "Inter", sans-serif;
}

.bot-message {
  /* Custom bot message styling */
  background: #e3f2fd;
  border-left: 4px solid #2196f3;
}
```

### Features

Add custom features like:

- Typing indicators
- Message timestamps
- File upload support
- Emoji reactions
- Message history

## Deployment

### Production Setup

1. Use HTTPS for all communications
2. Implement proper error handling
3. Add loading states and retry logic
4. Monitor API usage and performance
5. Implement proper logging

### Environment Configuration

```javascript
const config = {
  development: {
    botUrl: "http://localhost:5005/webhooks/rest/webhook",
  },
  production: {
    botUrl: "https://your-bot-domain.com/webhooks/rest/webhook",
  },
};
```

## Support

For technical support or customization requests, please refer to the main project documentation or contact the development team.
