import assert from 'node:assert/strict';
import { createServer } from 'vite';
const vite=await createServer({server:{middlewareMode:true},appType:'custom',logLevel:'error'});
try {
 const {chatTerminal}=await vite.ssrLoadModule('/src/chatTerminal.ts');
 const m=(wolt,session,terminal)=>({wolt,meta:session?{session}:{},terminal});
 const old='https://lodge.example/tui?session=old', current='https://lodge.example/tui?session=new';
 assert.equal(chatTerminal([m('astre','old',old),m('astre','new',current)],'astre'),current);
 assert.equal(chatTerminal([m('astre','old',old),m('astre','new',undefined)],'astre'),undefined,'never link old session after selection changes');
 assert.equal(chatTerminal([m('softie','new',current)],'astre'),undefined,'never borrow another wolt terminal');
 assert.equal(chatTerminal([m('astre','new','javascript:alert(1)')],'astre'),undefined);
 assert.equal(chatTerminal([m('astre','new','https://lodge.example/tui')],'astre'),undefined,'missing session fails closed');
 console.log('Chat terminal selection, switched-session fence and invalid URLs pass');
} finally { await vite.close(); }
