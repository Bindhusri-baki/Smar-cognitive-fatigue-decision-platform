// Popup script
document.addEventListener('DOMContentLoaded', async () => {
    // Get current status
    chrome.runtime.sendMessage({ action: 'getStatus' }, (response) => {
        if (response) {
            updateStatus(response);
        }
    });

    // Load saved token
    chrome.storage.local.get(['authToken'], (result) => {
        if (result.authToken) {
            document.getElementById('authToken').value = '••••••••••••';
        }
    });

    // Save token button
    document.getElementById('saveToken').addEventListener('click', () => {
        const token = document.getElementById('authToken').value;
        if (token && token !== '••••••••••••') {
            chrome.runtime.sendMessage({
                action: 'setAuthToken',
                token: token
            }, (response) => {
                if (response.success) {
                    alert('✅ Token saved successfully!');
                    document.getElementById('authToken').value = '••••••••••••';
                }
            });
        }
    });
});

function updateStatus(status) {
    const statusIndicator = document.getElementById('statusIndicator');
    const statusText = document.getElementById('statusText');
    const currentApp = document.getElementById('currentApp');
    const sessionId = document.getElementById('sessionId');

    if (status.tracking) {
        statusIndicator.className = 'indicator active';
        statusText.textContent = 'Tracking';
        currentApp.textContent = status.currentApp || 'Unknown';
    } else {
        statusIndicator.className = 'indicator inactive';
        statusText.textContent = 'Inactive';
        currentApp.textContent = '-';
    }

    sessionId.textContent = status.sessionId.substring(0, 20) + '...';
}
