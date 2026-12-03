# Browser Extension Icon Setup

## Quick Icon Solution

Since the image generation service is unavailable, you have two options:

### Option 1: Use Placeholder Icons (Quick)
Create simple colored square PNGs:
1. Open any image editor (Paint, Photoshop, etc.)
2. Create 3 images with purple/blue gradient:
   - `icon16.png` - 16x16 pixels
   - `icon48.png` - 48x48 pixels
   - `icon128.png` - 128x128 pixels
3. Save them in the `browser-extension` folder

### Option 2: Use Existing Icons
Copy any existing PNG icons you have and rename them to:
- `icon16.png`
- `icon48.png`
- `icon128.png`

### Option 3: Download Free Icons
1. Go to https://www.flaticon.com or https://icons8.com
2. Search for "brain" or "monitor" icons
3. Download in 16px, 48px, and 128px sizes
4. Save as `icon16.png`, `icon48.png`, `icon128.png`

## Temporary Workaround

For now, you can test the extension without icons by:
1. Removing the `icons` and `action.default_icon` sections from `manifest.json`
2. The extension will work but show a default Chrome icon

The extension functionality will work perfectly without custom icons!
