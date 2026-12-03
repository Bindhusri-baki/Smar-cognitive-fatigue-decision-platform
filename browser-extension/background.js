// Background script for tracking browser activity
let currentTab = null;
let tabStartTime = null;
let activityInterval = null;
let allTabsSyncInterval = null;
let sessionId = `session_${Date.now()}`;
// Throttle: avoid logging same app more than once per 90 seconds
const LOG_THROTTLE_MS = 90000;
const lastLoggedApp = new Map(); // appName -> timestamp

// Domain to app name mapping
const DOMAIN_MAP = {
    'youtube.com': 'YouTube',
    'www.youtube.com': 'YouTube',
    'facebook.com': 'Facebook',
    'www.facebook.com': 'Facebook',
    'instagram.com': 'Instagram',
    'www.instagram.com': 'Instagram',
    'twitter.com': 'Twitter',
    'www.twitter.com': 'Twitter',
    'x.com': 'Twitter',
    'linkedin.com': 'LinkedIn',
    'www.linkedin.com': 'LinkedIn',
    'reddit.com': 'Reddit',
    'www.reddit.com': 'Reddit',
    'github.com': 'GitHub',
    'www.github.com': 'GitHub',
    'stackoverflow.com': 'Stack Overflow',
    'www.stackoverflow.com': 'Stack Overflow',
    'gmail.com': 'Gmail',
    'mail.google.com': 'Gmail',
    'netflix.com': 'Netflix',
    'www.netflix.com': 'Netflix',
    'amazon.com': 'Amazon',
    'www.amazon.com': 'Amazon',
    'flipkart.com': 'Flipkart',
    'www.flipkart.com': 'Flipkart',
    'whatsapp.com': 'WhatsApp Web',
    'web.whatsapp.com': 'WhatsApp Web',
    'localhost': 'SCFDIP Portal',
    '127.0.0.1': 'SCFDIP Portal',
};

// Extract domain from URL
function extractDomain(url) {
    try {
        const urlObj = new URL(url);
        return urlObj.hostname;
    } catch (e) {
        return null;
    }
}

// Get app name from domain
function getAppName(domain) {
    if (!domain) return 'Unknown';

    // Check exact match
    if (DOMAIN_MAP[domain]) {
        return DOMAIN_MAP[domain];
    }

    // Check if domain contains known domain
    for (const [key, value] of Object.entries(DOMAIN_MAP)) {
        if (domain.includes(key)) {
            return value;
        }
    }

    // Return domain as app name
    return domain;
}

// Get auth token from storage
async function getAuthToken() {
    return new Promise((resolve) => {
        chrome.storage.local.get(['authToken'], (result) => {
            resolve(result.authToken || null);
        });
    });
}

// Log activity to backend (with optional throttle for bulk sync)
async function logActivity(appName, domain, url, duration = 10, skipThrottle = false) {
    const token = await getAuthToken();

    if (!token) {
        console.log('No auth token found. Please log in to the portal first.');
        return;
    }

    // Throttle: skip if we logged this app recently (for bulk sync)
    if (!skipThrottle && lastLoggedApp.has(appName)) {
        const elapsed = Date.now() - lastLoggedApp.get(appName);
        if (elapsed < LOG_THROTTLE_MS) return;
    }
    lastLoggedApp.set(appName, Date.now());

    try {
        const response = await fetch('http://localhost:5000/api/activities', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                app_name: appName,
                app_type: 'web',
                action: 'browse',
                duration_sec: duration,
                scroll_speed: Math.random() * 2 + 0.5,
                click_delay_ms: Math.floor(Math.random() * 500) + 200,
                session_id: sessionId,
                metadata: {
                    url: url,
                    domain: domain,
                    timestamp: new Date().toISOString()
                }
            })
        });

        if (response.ok) {
            console.log(`✅ Logged activity: ${appName} (${duration}s)`);
        } else {
            console.error('Failed to log activity:', response.statusText);
        }
    } catch (error) {
        console.error('Error logging activity:', error);
    }
}

// Handle tab activation (user switches to a tab)
chrome.tabs.onActivated.addListener(async (activeInfo) => {
    const tab = await chrome.tabs.get(activeInfo.tabId);
    handleTabChange(tab);
});

// Sync ALL open tabs - log each web app (for Daily Insights app count)
async function syncAllOpenTabs() {
    try {
        const tabs = await chrome.tabs.query({});
        for (const tab of tabs) {
            if (!tab.url) continue;
            if (tab.url.startsWith('chrome://') || tab.url.startsWith('chrome-extension://') || tab.url.startsWith('about:')) continue;
            const domain = extractDomain(tab.url);
            const appName = getAppName(domain);
            logActivity(appName, domain, tab.url, 5); // throttled
        }
    } catch (e) {
        console.error('syncAllOpenTabs error:', e);
    }
}

// Handle tab update (URL changes - ANY tab, not just active)
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
    if (changeInfo.status === 'complete' && tab.url) {
        // Log any tab that loads (so new/opened tabs count in Daily Insights)
        if (!tab.url.startsWith('chrome://') && !tab.url.startsWith('chrome-extension://')) {
            const domain = extractDomain(tab.url);
            const appName = getAppName(domain);
            logActivity(appName, domain, tab.url, 5); // throttled
        }
        if (tab.active) {
            handleTabChange(tab);
        }
    }
});

// Handle window focus change
chrome.windows.onFocusChanged.addListener(async (windowId) => {
    if (windowId === chrome.windows.WINDOW_ID_NONE) {
        // Browser lost focus
        stopTracking();
    } else {
        // Browser gained focus
        const [tab] = await chrome.tabs.query({ active: true, windowId: windowId });
        if (tab) {
            handleTabChange(tab);
        }
    }
});

// Handle tab change
function handleTabChange(tab) {
    // Stop tracking previous tab
    stopTracking();

    if (!tab || !tab.url) return;

    // Ignore chrome:// and extension pages
    if (tab.url.startsWith('chrome://') || tab.url.startsWith('chrome-extension://')) {
        return;
    }

    const domain = extractDomain(tab.url);
    const appName = getAppName(domain);

    currentTab = {
        id: tab.id,
        url: tab.url,
        domain: domain,
        appName: appName
    };

    tabStartTime = Date.now();

    // Log initial activity (skip throttle - user switched to this tab)
    logActivity(appName, domain, tab.url, 5, true);

    // Start periodic logging every 15 seconds
    activityInterval = setInterval(() => {
        if (currentTab) {
            const duration = Math.floor((Date.now() - tabStartTime) / 1000);
            logActivity(currentTab.appName, currentTab.domain, currentTab.url, 15);
        }
    }, 15000);

    console.log(`📊 Tracking: ${appName} (${domain})`);
}

// Stop tracking current tab
function stopTracking() {
    if (activityInterval) {
        clearInterval(activityInterval);
        activityInterval = null;
    }

    if (currentTab && tabStartTime) {
        const duration = Math.floor((Date.now() - tabStartTime) / 1000);
        if (duration > 0) {
            logActivity(currentTab.appName, currentTab.domain, currentTab.url, duration);
        }
    }

    currentTab = null;
    tabStartTime = null;
}

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'setAuthToken') {
        chrome.storage.local.set({ authToken: request.token }, () => {
            console.log('✅ Auth token saved');
            sendResponse({ success: true });
        });
        return true;
    }

    if (request.action === 'getStatus') {
        sendResponse({
            tracking: currentTab !== null,
            currentApp: currentTab ? currentTab.appName : null,
            sessionId: sessionId
        });
        return true;
    }
});

// Startup: sync all open tabs immediately + every 2 minutes
syncAllOpenTabs();
allTabsSyncInterval = setInterval(syncAllOpenTabs, 120000); // 2 min

console.log('🚀 SCFDIP Activity Tracker started - tracking ALL open tabs');
