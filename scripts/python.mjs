import {spawnSync} from 'node:child_process';
const result=spawnSync(process.env.PYTHON || (process.platform==='win32'?'python':'python3'),process.argv.slice(2),{stdio:'inherit'});
if(result.error){console.error(result.error.message);process.exit(1);}process.exit(result.status??1);
