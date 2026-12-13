import {createRequire} from 'node:module';
import test from 'node:test';
import assert from 'node:assert/strict';
const require=createRequire(import.meta.url);
const {rank}=require('../assets/site-search.js');
const docs=require('../assets/search-index.json');
test('exact article titles beat other pages mentioning the title',()=>{
 for(const query of ['The Third Institution','Fieldlight Institute The Third Institution','fieldlight: the third institution'])
   assert.equal(rank(docs,query)[0].doc.url,'/writing/the-third-institution/');
});
test('body language is searchable and all terms must occur',()=>{
 const q='familiar name or fluent response';
 assert(rank(docs,q).some(r=>r.doc.url==='/writing/the-third-institution/'));
 assert.equal(rank(docs,'unfindablexyzzy').length,0);
 assert.equal(rank(docs,'  ').length,0);
});
test('punctuation and unicode are normalized',()=>{
 const fixture=[{title:'Mémoire — ζωή',text:'',headings:'',description:''}];
 assert.equal(rank(fixture,'memoire ζωή').length,1);
});
