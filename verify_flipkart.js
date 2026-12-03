async function verify() {
    const API_URL = 'http://localhost:5000/api';
    const timestamp = Date.now();
    const username = `testuser_${timestamp}`;

    try {
        console.log('1. Registering test user...');
        const regRes = await fetch(`${API_URL}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username,
                email: `${username}@example.com`,
                password: 'password123'
            })
        });

        if (!regRes.ok) {
            throw new Error(`Registration failed: ${await regRes.text()}`);
        }

        const { token } = await regRes.json();
        const headers = {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        };
        console.log('✅ User registered');

        console.log('2. Logging activity for Flipkart...');
        await fetch(`${API_URL}/activities`, {
            method: 'POST',
            headers,
            body: JSON.stringify({
                app_name: 'Flipkart',
                action: 'scroll',
                duration_sec: 25,
                session_id: `session_${timestamp}`
            })
        });

        console.log('3. Logging another activity with different action...');
        await fetch(`${API_URL}/activities`, {
            method: 'POST',
            headers,
            body: JSON.stringify({
                app_name: 'Chrome',
                action: 'click',
                duration_sec: 10,
                session_id: `session_${timestamp}`
            })
        });

        console.log('4. Fetching stats...');
        const statsRes = await fetch(`${API_URL}/users/stats`, { headers });
        const statsData = await statsRes.json();
        console.log('Stats Response:', JSON.stringify(statsData, null, 2));

        const appList = statsData.activity.app_list;
        const actionList = statsData.activity.action_list;

        console.log('App list returned:', appList);
        console.log('Action list returned:', actionList);

        const flipkartFound = appList.includes('Flipkart');
        const scrollFound = actionList.includes('scroll');
        const clickFound = actionList.includes('click');

        if (flipkartFound && scrollFound && clickFound) {
            console.log('✅ VERIFICATION SUCCESSFUL: Flipkart found and action list is correct.');
        } else {
            console.error('❌ VERIFICATION FAILED: Mismatch in expected apps or actions.');
            process.exit(1);
        }

    } catch (error) {
        console.error('❌ Verification script failed:', error.message);
        process.exit(1);
    }
}

verify();
