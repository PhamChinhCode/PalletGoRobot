import fs from 'fs';
const P=process.argv[2]+'/project/';
const G={ghost:true}, Y='#f2c21a',R='#d23b35',S='#aeb4ba',W='#f3d5dc',K='#3a3f45';
const wood='#a8703c';
const pal=(c,at,main)=>({material:'PLA',grams:'250 g',at,shapes:[
 ...[-39,0,39].map(q=>({box:[100,12,4],at:[0,q,2],color:wood})),
 ...[-44,0,44].flatMap(a=>[-39,0,39].map(q=>({box:[12,12,18],at:[a,q,13],color:'#8f5c2e'}))),
 ...(main?[-44.5,-29.7,-14.8,0,14.8,29.7,44.5].map(a=>({box:[11,90,4],at:[a,0,24],color:'#b87f48'})):[{box:[100,90,4],at:[0,0,24],color:'#b87f48'}]),
 ...[-21,21].flatMap(a=>[-21,21].flatMap(q=>[{box:[40,40,40],round:2,at:[a,q,46],color:c},
   {box:[26,.6,26],at:[a,q-20.1,46],color:'#22262b',...G},{box:[12,.6,12],at:[a,q-20.5,46],color:c,...G},
   {box:[26,.6,26],at:[a,q+20.1,46],color:'#22262b',...G},{box:[26,26,.6],at:[a,q,66.1],color:'#22262b',...G},{box:[12,12,.6],at:[a,q,66.5],color:c,...G}]))]});
const rack={material:'PLA',fixed:true,at:[7,-573,0],shapes:[
 ...[25,145,265].map(z=>({box:[260,120,3],at:[0,0,z-1.5],color:'#c9ced3'})),
 ...[-124,0,124].flatMap(x=>[-54,54].map(y=>({box:[12,12,265],at:[x,y,132.5],color:K}))),
 ...[-124,0,124].flatMap(x=>[35,155].flatMap(z=>[{tube:[[x,-50,z],[x,48,z+52]],d:7,color:K},{tube:[[x,48,z+52],[x,-50,z+104]],d:7,color:K}]))]};
const d=(t,f,j,to)=>({t,for:f,drive:j,to,hold:999});
const N='truc_nang',D='truc_day',Q='truc_quay',X='truc_ngang';
const wheels=(t,f,a)=>['banh_truoc_phai','banh_sau_phai','banh_truoc_trai','banh_sau_trai'].map((j,i)=>d(t,f,j,a[i]));
const FX=['tay.dai','ngang.dai_omega','tru.dai_quay'];
const la=['nang.la[0]','nang.la[1]'];
const tab={title:'Try it',show:'world',format:'2.126',physics:6,result:'simulated',place:'factory',design:{fixed:true,hollow:la,flexible:FX,standIns:Object.fromEntries(FX.map(k=>[k,[]]))},
joints:Object.fromEntries([X,Q,N,D,'banh_truoc_phai','banh_sau_phai','banh_truoc_trai','banh_sau_trai'].map(j=>[j,j===N?{sound:'motor',friction:'40 N'}:{sound:'motor'}])),
props:{h1:pal(S,[-55,8,119.5]),h2:pal(R,[-55,102,119.5]),h3:pal(W,[-55,196,119.5]),h4:pal(R,[55,102,119.5]),h5:pal(S,[55,196,119.5]),h6:pal(W,[-55,196,259.5])},
camera:{from:[48,16],at:[0,-130,240],span:1350},
scenes:[
{title:'Gắp từ sàn',seconds:27,expect:['pallet on tang_2.dai'],props:{pallet:pal(Y,[0,-419,.5],1)},steps:[
 {...d(.4,1.2,D,100),button:'Gắp pallet vào khoang'},d(1.8,1.6,N,13),d(3.6,1.6,D,192),d(5.5,2.4,N,156.5),d(8.1,2.4,Q,180),d(10.7,.9,X,55),d(10.7,2.2,N,296.5),
 d(13.1,2.4,D,27),d(15.8,.8,N,271.5),d(16.8,1.6,D,140),{t:18.4,for:2,carry:'pallet',to:[55,81,259.5],lift:0,hand:false},d(18.6,1.8,N,156.5),d(18.6,.9,X,0),d(20.6,2.2,Q,0),d(23,1.8,D,0),d(24.9,.8,N,110)]},
{title:'Trả lên kệ',seconds:29,design:{fixed:false,hollow:la,flexible:FX,standIns:Object.fromEntries(FX.map(k=>[k,[]]))},expect:['pallet on rack','k1 on rack','k2 on rack'],props:{rack,pallet:pal(Y,[55,102,259.5],1),k1:pal(R,[68,-573,145.5]),k2:pal(S,[-55,-573,25.5])},steps:[
 {t:.4,for:1.8,carry:'pallet',to:[55,8,259.5],lift:0,hand:false,button:'Lấy pallet ra kệ'},d(.4,1.5,D,140),d(2,.7,N,156.5),d(2.8,2.2,Q,180),d(5.1,1.8,N,271.5),d(5.1,.9,X,55),d(7.1,1.6,D,27),
 d(8.9,.8,N,296.5),d(9.9,2.4,D,192),d(12.5,.9,X,0),d(12.5,2.2,N,172),d(14.9,2.4,Q,0),d(17.4,.9,X,-55),d(17.4,1.5,D,92),{t:19.1,for:2.2,carry:'design',to:[0,-160,2],lift:0,hand:false},d(21.5,1.6,D,186),d(23.3,.9,N,158),d(24.4,1.7,D,92),{t:26.3,for:2.2,carry:'design',to:[0,0,2],lift:0,hand:false}]},
{title:'Chạy mọi hướng',seconds:12,result:'illustrated',design:{fixed:false,hollow:la,flexible:FX,standIns:Object.fromEntries(FX.map(k=>[k,[]]))},expect:['design stays upright'],props:{...Object.fromEntries(['h1','h2','h3','h4','h5','h6'].map(k=>[k,null])),
  line:{fixed:true,shapes:[{box:[1500,20,.6],at:[0,0,.3],color:'#17191c',...G},{box:[20,1500,.6],at:[0,0,.3],color:'#17191c',...G}]}},camera:{from:[35,28],at:[0,0,180],span:1500},steps:[
 {t:.4,for:2,carry:'design',to:[300,0,2],lift:0,hand:false,button:'Đi ngang'},...wheels(.4,2,[-340,340,-340,340]),{t:2.8,for:2,carry:'design',to:[0,0,2],lift:0,hand:false},...wheels(2.8,2,[0,0,0,0]),
 {t:6,for:2,carry:'design',to:[0,-300,2],lift:0,hand:false,button:'Đi thẳng'},...wheels(6,2,[340,340,-340,-340]),{t:8.4,for:2,carry:'design',to:[0,0,2],lift:0,hand:false},...wheels(8.4,2,[0,0,0,0])]}]};
fs.writeFileSync(P+'try_it.tab.txt',JSON.stringify(tab)+'\n');
