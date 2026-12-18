import {defineConfig} from 'vite'
import fs from 'node:fs'
export default defineConfig({
 server:{fs:{allow:['.','../data'],deny:['**/input/**','**/references/**','**/qa/**','**/.env*']}},
 plugins:[{name:'local-reference',configureServer(server){
 server.middlewares.use('/local-reference',(req,res,next)=>{
 const path=req.url||''
 if(!/^\/(views\.json|\d+\.jpg)$/.test(path)||!fs.existsSync('../references/local'+path))return next()
 res.setHeader('Content-Type',path.endsWith('.jpg')?'image/jpeg':'application/json')
 fs.createReadStream('../references/local'+path).pipe(res)
 })
 }}]
})
