// Opens a browser for the tests; uses the one already on the machine when there is one.
const fs = require('fs'), pw = require('playwright');
module.exports = (name = 'chromium', o = {}) => { const own = '/opt/pw-browsers/chromium'; return pw[name].launch(name === 'chromium' && fs.existsSync(own) ? Object.assign({ executablePath: own }, o) : o); };
