'use strict';
// ---- Plush: a stuffed toy that fights with its weight. Paw bops, belly bumps, pillow throws, and a big soft bum ----
// Strikes are [wind-up, contact, follow-through]. It squashes to load (sq), stretches into the blow and wobbles home. tip pitches the whole toy over its feet, twist turns the bum
// to the foe while lk keeps the face in the picture. lean stays under 14 and the near arm ba between -76 and 100 (or right up, about 200 / -148): further tears the armpit fur
{
  const U = o => P(Object.assign({ lean: 0, head: 0, fa: [46, 84], ba: [4, 44], fl: [9, 0], bl: [-9, 0] }, o));
  const K = o => U(Object.assign({ ul: .6, ur: .6 }, o)); // in a strike the feet go where the pose puts them, they are not nailed to the floor
  STYLES.plush = {
  label: 'PLUSH POWER',
  idle: { rate: .09, bob: 0, puff: .012, rock: 1.6 }, walk: { waddle: 45, knee: 52, roll: 9, yaw: 12, sq: .015, rate: 1.35, amp: 22, lift: 0, bob: 0, sway: 0 },
  seq: { // a toy on a shelf wakes up, pops to its feet and waves
    intro: [[0, 'lose'], [22, 'lose'], [32, 'winB'], [42, 'win'], [56, 'winB'], [66, 'stance'], [78, 'taunt'], [87, 'tauntB'], [96, 'taunt'], [105, 'tauntB'], [120, 'stance']],
    // the super: a bump every 6 frames, then he sinks down and lands the last one (frame 52) as a cannonball
    lock: [[0, 'flurryA'], [3, 'flurryW'], [6, 'flurryA'], [9, 'flurryW'], [12, 'flurryB'], [15, 'flurryW'], [18, 'flurryC'], [21, 'flurryW'], [24, 'flurryA'], [27, 'flurryW'], [30, 'flurryB'], [33, 'flurryW'], [36, 'flurryC'], [39, 'flurryW'], [42, 'flurryA'], [47, 'flurryS'], [51, 'flurryD'], [60, 'flurryD']],
    win: [[0, 'stance'], [10, 'winB'], [32, 'win']], winLoop: [32, 44] },
  poses: {
    stance:U({lean:2,tip:3,fa:[52,92],ba:[-10,58]}), crouch:U({tip:4,fa:[58,88],ba:[18,60],fl:[70,70],bl:[60,60],sq:-.22}), block:U({tip:-7,head:6,fa:[88,128],ba:[78,124],hb:.3,fl:[14,0],bl:[-12,0],sq:-.05}),
    cblock:U({tip:2,head:6,fa:[88,128],ba:[78,124],hb:.3,fl:[70,70],bl:[60,60],sq:-.26}), dash:U({tip:20,head:-10,fa:[-34,-20],ba:[-50,-30],fl:[34,20],bl:[-40,-44],sq:.06}),
    backdash:U({tip:-13,head:8,fa:[88,104],ba:[66,90],hb:.25,fl:[38,38],bl:[6,-10],sq:-.06}), run:U({tip:24,head:-14,fa:[-40,-24],ba:[-56,-36],fl:[40,20],bl:[-40,-50]}),
    slip:U({tip:9,lean:8,head:4,fa:[40,90],ba:[-20,10],fl:[22,12],bl:[-22,-22],sq:-.16}), land:U({tip:4,fa:[70,60],ba:[-40,-30],fl:[20,14],bl:[-20,-14],sq:-.24}),
    jump:U({tip:-6,fa:[118,128],ba:[-70,-84],fl:[40,40],bl:[20,10],fit:0,dy:-10,sq:.06}), jumpUp:U({tip:2,fa:[60,50],ba:[-40,-30],fl:[6,-4],bl:[-10,-20],fit:0,dy:-10,sq:.15}),
    tuck:U({lean:10,head:10,fa:[74,98],ba:[64,92],hb:.3,fl:[84,84],bl:[76,76],fit:0,sq:-.10}),
    jab:[K({tip:-4,twist:12,lk:-12,fa:[44,138],ba:[0,50],dx:-6,sq:-.03}),K({tip:8,twist:-12,lk:12,fa:[108,102],ba:[-24,20],dx:0,sq:.04}),K({tip:3,fa:[70,100]})],
    straight:[K({tip:-9,twist:-36,lk:20,fa:[74,100],ba:[-66,-30],dx:-8,sq:-.07}),K({tip:17,yh:5,yc:16,lk:2,fa:[-40,-20],ba:[108,104],hb:.3,fl:[14,4],bl:[-30,-32],dx:0,sq:.05}),K({tip:11,twist:8,lk:-8,fa:[-10,10],ba:[66,40],hb:.2,dx:8,sq:-.06})],
    lkick:[K({tip:10,fl:[40,-50],fa:[50,90],ba:[0,60],dx:-8,sq:-.16}),K({tip:-31,head:12,fl:[88,88],bl:[-8,-4],fa:[10,40],ba:[-60,-40],dx:25,sq:.05}),K({tip:-8,fl:[40,0],dx:8,sq:-.08})],
    hkick:[K({tip:8,twist:-66,lk:24,fa:[70,96],ba:[56,90],dx:-10,sq:-.18}),K({tip:-34,twist:-128,lk:30,fa:[60,70],ba:[64,76],fl:[6,6],bl:[-10,-10],dx:54,sq:.02}),K({tip:-12,twist:-112,lk:30,fa:[40,60],ba:[40,60],dx:24,sq:-.11})],
    cjab:[K({tip:0,fa:[44,130],ba:[18,60],fl:[70,70],bl:[60,60],sq:-.26}),K({tip:6,fa:[96,108],ba:[-10,20],fl:[64,64],bl:[56,56],dx:-10,sq:-.18}),K({tip:3,fa:[70,104],ba:[8,46],fl:[68,68],bl:[60,60],dx:-2,sq:-.23})],
    cupper:[K({tip:10,fa:[-10,20],ba:[-30,0],fl:[66,66],bl:[56,56],sq:-.32}),K({tip:-8,head:-6,fa:[160,168],ba:[202,192],fl:[6,0],bl:[-12,-16],dx:12,sq:.19}),K({tip:-3,fa:[120,130],ba:[230,222],sq:-.10})],
    cshort:[K({tip:6,fl:[60,-30],bl:[50,50],fa:[58,88],ba:[18,60],sq:-.24,dx:-4}),K({tip:-16,head:8,fl:[86,86],bl:[50,50],fa:[20,40],ba:[-40,-30],dx:20,sq:-.20})],
    sweep:[K({tip:8,twist:-60,lk:24,fa:[70,96],ba:[56,90],dx:-12,sq:-.20}),K({tip:-14,twist:-126,lk:30,fa:[60,70],ba:[64,76],fl:[76,76],bl:[68,68],dx:50,sq:-.27}),K({tip:4,twist:-112,lk:28,fa:[50,60],ba:[50,60],fl:[72,72],bl:[68,68],dx:38,sq:-.18})],
    lunge:[K({tip:-12,fa:[-50,-30],ba:[-66,-46],fl:[26,0],bl:[-12,-10],dx:-12,sq:-.14}),K({tip:32,head:-18,yh:5,yc:14,fa:[116,108],ba:[104,96],hb:.3,fl:[14,4],bl:[-50,-54],dx:0,sq:.10,arc:[9,7,11],whip:5}),K({tip:20,head:-8,yc:8,fa:[74,54],ba:[64,44],hb:.2,dx:6,sq:-.16})],
    roundhouse:[K({tip:6,fa:[60,90],ba:[30,70],sq:-.14}),K({tip:8,fa:[100,96],ba:[-76,-80],hb:.3,fl:[14,8],bl:[-20,-24],dx:-8,sq:.08,turn:-360,spinEnd:-360}),K({tip:5,lean:4,fa:[92,88],ba:[-70,-74],hb:.3,dx:0,sq:-.08})],
    stepknee:[K({tip:-12,fa:[20,50],ba:[-10,20],fl:[30,0],dx:-8,sq:-.10}),K({tip:27,head:-4,fa:[-44,-24],ba:[-60,-40],fl:[20,10],bl:[-34,-36],dx:10,sq:.06,whip:5}),K({tip:14,fa:[10,30],ba:[-20,0],dx:8,sq:-.06})],
    crush:[K({tip:-15,head:-4,fa:[158,166],ba:[200,192],fl:[20,6],bl:[-10,-6],dx:-8,sq:.15}),K({tip:27,head:-10,yh:5,yc:14,fa:[116,104],ba:[110,98],hb:.3,fl:[14,6],bl:[-36,-38],dx:-4,sq:-.14,whip:5}),K({tip:20,yc:6,fa:[66,42],ba:[56,32],hb:.2,dx:6,sq:-.22})],
    hop:[K({tip:8,fa:[-20,0],ba:[-40,-20],sq:-.32}),K({tip:-24,head:4,fa:[140,150],ba:[-70,-84],fl:[44,44],bl:[20,10],dy:-38,dx:30,sq:.12}),K({tip:0,fa:[90,90],ba:[-60,-60],sq:-.22})],
    ajab:[K({fa:[60,140],fl:[30,30],bl:[10,0],fit:0,dy:-12}),K({tip:8,dx:-22,fa:[112,108],ba:[-60,-60],fl:[20,10],bl:[-10,-20],fit:0,dy:-12,sq:.05})],
    astraight:[K({tip:-14,fa:[150,160],ba:[206,196],fl:[30,30],bl:[10,0],fit:0,dy:-12,sq:.08}),K({tip:38,yc:14,dx:-10,head:-18,fa:[100,88],ba:[92,82],hb:.35,fl:[0,-10],bl:[-20,-30],fit:0,dy:-12,sq:-.06})],
    akick:[K({tip:6,fl:[60,-20],bl:[50,-30],fit:0,dy:-12,sq:-.10}),K({tip:-22,head:10,fa:[-20,0],ba:[-60,-50],fl:[62,62],bl:[54,54],fit:0,dy:-12,dx:8,sq:.08})],
    ahkick:[K({tip:6,twist:-70,lk:24,fl:[70,70],bl:[60,60],fa:[70,96],ba:[56,90],fit:0,dy:-16,sq:-.12}),K({tip:-40,twist:-128,lk:30,fa:[70,90],ba:[70,90],fl:[66,66],bl:[58,58],fit:0,dy:-16,dx:44,sq:.05})],
    wakekick:[K({tip:10,fa:[-20,0],ba:[-40,-20],fl:[60,60],bl:[50,50],sq:-.32}),K({tip:-22,head:4,fa:[-50,-40],ba:[-66,-50],fl:[30,20],bl:[-14,-18],dx:46,sq:.12}),K({tip:-6,dx:12,sq:-.10})],
    bump:[K({tip:14,fa:[70,60],ba:[40,40],bl:[-20,-20],dx:-12,sq:-.10}),K({tip:-25,head:2,fa:[-46,-30],ba:[-66,-50],fl:[26,20],bl:[-20,-26],dx:56,sq:-.04}),K({tip:-10,fa:[10,30],ba:[-40,-20],dx:32,sq:.08})],
    shove:[K({tip:-8,fa:[60,130],ba:[44,126],dx:-4,sq:-.10}),K({tip:18,head:-8,yh:5,yc:14,fa:[108,104],ba:[102,98],hb:.3,bl:[-30,-30],dx:0,sq:.05}),K({tip:8,yc:6,fa:[70,80],ba:[60,66],hb:.2,dx:4})],
    grab:[K({tip:-8,fa:[92,92],ba:[-70,-76],hb:.4,dx:-2,sq:.07}),K({tip:12,head:-2,yh:5,yc:14,fa:[88,104],ba:[80,100],hb:.3,dx:4,sq:-.06})],
    throwSwing:U({tip:-6,head:4,fa:[168,176],ba:[192,184],fl:[10,4],bl:[-10,-4],sq:.16}),
    upper:[K({tip:8,fa:[-10,20],ba:[-30,0],sq:-.34}),K({tip:-6,fa:[162,168],ba:[200,192],fl:[-4,-10],bl:[-20,-28],fit:0,dy:-12,sq:.22})],
    fireball:[K({tip:-10,twist:-24,fa:[30,100],ba:[-30,40],dx:-6,sq:-.12}),K({tip:12,yh:5,yc:16,fa:[100,96],ba:[92,90],hb:.3,bl:[-22,-22],dx:10,sq:.07}),K({tip:4,yc:8,fa:[66,70],ba:[54,60],hb:.15,sq:-.04})],
    rushpunch:[K({tip:12,twist:-90,lk:24,fa:[70,96],ba:[56,90],dx:-10,sq:-.24}),K({tip:-36,twist:-130,lk:30,fa:[60,70],ba:[64,76],fl:[26,16],bl:[-26,-30],dx:34,sq:.06}),K({tip:-10,twist:-116,lk:30,dx:14,sq:-.12})],
    flurryA:U({tip:-34,twist:-116,lk:30,fa:[60,70],ba:[64,76],dx:44,sq:.04}), flurryB:U({tip:-24,twist:-146,lk:34,fa:[90,100],ba:[84,96],dx:46,sq:-.10}),
    flurryC:U({tip:-44,twist:-130,lk:30,fa:[110,120],ba:[100,116],fl:[40,40],bl:[30,30],dy:-18,dx:46,sq:.10}), flurryS:U({tip:12,twist:-104,lk:26,fa:[70,96],ba:[56,90],fl:[14,10],bl:[-14,-10],dx:-4,sq:-.32}), flurryD:U({tip:-46,twist:-128,lk:34,fa:[76,88],ba:[62,76],fl:[50,50],bl:[40,40],dy:-20,dx:52,sq:.14}),
    flurryW:U({tip:-4,twist:-126,lk:30,fa:[60,90],ba:[50,84],dx:12,sq:-.18}),
    squish:[K({tip:6,head:8,fa:[84,128],ba:[66,128],fl:[66,66],bl:[56,56],sq:-.34}),K({tip:-14,fa:[130,138],ba:[-70,-84],fl:[14,8],bl:[-16,-18],dx:54,sq:.24}),K({fa:[80,80],ba:[-50,-50],dx:14,sq:-.16})],
    superPose:U({tip:-10,head:-4,fa:[134,142],ba:[-146,-156],fl:[14,6],bl:[-16,-10],sq:.12}), hitHigh:U({tip:-13,head:-6,fa:[30,20],ba:[-50,-56],fl:[20,14],bl:[-4,-4],dx:-8,sq:.06}),
    hitLow:U({lean:8,tip:14,head:10,fa:[50,60],ba:[40,50],dx:-8,sq:-.14}), hitGut:U({lean:12,tip:14,head:4,fa:[84,78],ba:[74,70],fl:[24,20],bl:[0,0],dx:-16,sq:-.20}),
    hitHard:U({tip:-24,head:-8,fa:[70,90],ba:[-66,-80],hb:.3,fl:[34,30],bl:[-4,-10],dx:-14,sq:.10}), hitLeg:U({tip:16,head:4,fa:[70,60],ba:[-50,-40],fl:[-20,-30],bl:[-10,-10],dx:-6,sq:-.08}),
    hitCrouch:U({tip:-16,head:-8,fa:[50,40],ba:[-50,-50],fl:[74,74],bl:[66,66],dx:-6,sq:-.30}), crumple:U({lean:14,tip:30,head:20,fa:[30,20],ba:[10,10],fl:[60,60],bl:[50,50],sq:-.24}),
    splat:U({tip:-6,head:-10,fa:[110,120],ba:[-70,-84],hb:.3,fl:[26,26],bl:[-26,-26],fit:0,sq:.12}), juggle:U({tip:-38,head:2,dy:-8,fa:[112,122],ba:[72,92],hb:.3,fl:[40,44],bl:[16,18],fit:0,sq:.08}),
    spun:U({tip:-10,fa:[96,100],ba:[-76,-80],fl:[20,24],bl:[-20,-24],fit:0,sq:.06}), down:U({tip:-84,fa:[60,30],ba:[40,16],hf:.6,hb:.6,fl:[18,18],bl:[-4,-4],sq:-.10}),
    getup:U({tip:16,fa:[50,30],ba:[20,10],fl:[66,66],bl:[56,56],sq:-.26}), lose:U({lean:12,tip:8,head:20,fa:[14,8],ba:[6,2],fl:[74,74],bl:[66,66],sq:-.16}),
    win:U({tip:-7,head:-4,fa:[140,150],ba:[-148,-158],fl:[14,4],bl:[-14,-4],sq:.10}), winB:U({tip:2,fa:[112,120],ba:[-128,-138],fl:[20,12],bl:[-20,-12],sq:-.20}),
    knee:[K({tip:10,twist:-70,lk:24,fa:[70,96],ba:[56,90],fl:[50,50],bl:[40,40],dx:-6,sq:-.28}),K({tip:-44,twist:-126,lk:34,fa:[72,84],ba:[60,74],fl:[50,50],bl:[40,40],fit:0,dy:-14,dx:20,sq:.07})],
    taunt:U({tip:-5,fa:[128,156],ba:[20,60],lk:-10,sq:.05}), tauntB:U({tip:3,fa:[112,104],ba:[20,60],lk:-10,sq:-.03}),
  },
  };
}
