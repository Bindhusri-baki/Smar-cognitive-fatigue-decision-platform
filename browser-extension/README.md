# SCFDIP Browser Activity Tracker Extension

A Chrome extension that automatically tracks your browsing activity for cognitive fatigue detection.

## Features

- 🔍 **Automatic Detection**: Tracks which websites you visit in real-time
- 📊 **Activity Logging**: Sends browsing data to the SCFDIP backend
- 🎯 **Smart Recognition**: Identifies popular websites (YouTube, Facebook, Instagram, etc.)
- ⏱️ **Duration Tracking**: Monitors how long you spend on each website
- 🔐 **Secure**: Uses authentication tokens to protect your data

## Installation

1. **Open Chrome Extensions**
   - Go to `chrome://extensions/`
   - Enable "Developer mode" (toggle in top right)

2. **Load the Extension**
   - Click "Load unpacked"
   - Select the `browser-extension` folder
   - The extension icon should appear in your toolbar

3. **Get Your Auth Token**
   - Log in to the SCFDIP portal (http://localhost:5173)
   - Open DevTools (F12)
   - Go to **Application** → **Local Storage** → `http://localhost:5173`
   - Copy the value of the `token` key

4. **Configure the Extension**
   - Click the extension icon in your toolbar
   - Paste your auth token in the input field
   - Click "Save Token"
   - Status should show "Tracking" with a green indicator

## How It Works

1. **Tab Monitoring**: The extension monitors your active browser tab
2. **Domain Detection**: Extracts the domain from the current URL
3. **App Identification**: Maps domains to app names (e.g., youtube.com → YouTube)
4. **Activity Logging**: Sends activity data to the backend every 15 seconds
5. **Real-time Updates**: Your dashboard updates automatically with browsing data

## Supported Websites

The extension recognizes these popular websites:
- YouTube, Facebook, Instagram, Twitter/X
- LinkedIn, Reddit, GitHub, Stack Overflow
- Gmail, Netflix, Amazon, Flipkart
- WhatsApp Web
- ...and any other website (shown by domain name)

## Privacy

- Only tracks browsing when you're logged in to SCFDIP
- Data is sent only to your local backend (localhost:3000)
- No data is sent to external servers
- You can disable tracking by removing the auth token

## Troubleshooting

**Extension not tracking:**
- Make sure you've saved your auth token
- Check that the backend is running (http://localhost:3000)
- Verify you're logged in to the portal

**Token not working:**
- Make sure you copied the correct token from Local Storage
- Try logging out and logging back in to get a fresh token
- Check browser console for error messages

## Development

The extension consists of:
- `manifest.json` - Extension configuration
- `background.js` - Tab tracking and activity logging
- `popup.html` - Extension popup UI
- `popup.js` - Popup functionality

To modify the domain mapping, edit the `DOMAIN_MAP` object in `background.js`.
