'use strict';
// ---- Plush: a stuffed toy that fights with its weight. Paw bops, belly bumps, pillow throws, and a big soft bum ----
// Strikes are [wind-up, contact, follow-through]. It squashes to load (sq), stretches into the blow and wobbles home. tip pitches the whole toy over its feet, twist turns the bum
// to the foe while lk keeps the face in the picture. lean stays under 14 and the near arm ba between -76 and 100 (or right up, about 200 / -148): further tears the armpit fur
{
  const U = o => P(Object.assign({ lean: 0, head: 0, fa: [46, 84], ba: [4, 44], fl: [9, 0], bl: [-9, 0] }, o));
  const K = o => U(Object.assign({ ul: .6, ur: .6 }, o)); // in a strike the feet go where the pose puts them, they are not nailed to the floor
  // wind-up, contact, follow-through. The squash has its own slow spring, so it lets go at `at` (share of the start-up), about five frames before the blow: that way the hit, and the
  // freeze that holds it on the screen, show him stretched at full reach. The trunk goes first, the paws whip after it in the last two frames
  const TRUNK = { lean: 1, tip: 1, twist: 1, yh: 1, yc: 1, dx: 1, fl: 1, bl: 1 };
  const BLOW = (w, c, f, at) => { const go = Object.assign({}, w, { sq: c.sq }), m = lerpPose(w, c, .12), h = lerpPose(w, c, .5); for (const k in TRUNK) m[k] = h[k]; m.sq = c.sq; return TK(w, c, [[.42 * Math.min(1, at * 1.6), 0], [at, 0], [at + .01, go], [at + (1 - at) * .6, m], [1, 1], [2, 1], [2.07, c], [2.45, f]]); };
  STYLES.plush = {
  label: 'PLUSH POWER',
  idle: { rate: .09, bob: 0, puff: .022, rock: 1.6, alt: 'stanceB' }, walk: { waddle: 36, knee: 28, roll: 9, yaw: 12, sq: .015, rate: 1.35, amp: 22, lift: 0, bob: 0, sway: 0 },
  seq: { // a toy on a shelf wakes up, pops to its feet and waves
    intro: [[0, 'lose'], [22, 'lose'], [32, 'winB'], [42, 'win'], [56, 'winB'], [66, 'stance'], [78, 'taunt'], [87, 'tauntB'], [96, 'taunt'], [105, 'tauntB'], [120, 'stance']],
    // the super: a bump every 6 frames, then he sinks down and lands the last one (frame 52) as a cannonball
    lock: [[0, 'flurryA'], [3, 'flurryW'], [6, 'flurryA'], [9, 'flurryW'], [12, 'flurryB'], [15, 'flurryW'], [18, 'flurryC'], [21, 'flurryW'], [24, 'flurryA'], [27, 'flurryW'], [30, 'flurryB'], [33, 'flurryW'], [36, 'flurryC'], [39, 'flurryW'], [42, 'flurryA'], [47, 'flurryS'], [51, 'flurryD'], [60, 'flurryD']],
    win: [[0, 'stance'], [10, 'winB'], [32, 'win']], winLoop: [32, 44] },
  poses: {
    stance:U({lean:2,tip:3,fa:[52,92],ba:[-10,58]}), crouch:U({tip:4,fa:[58,88],ba:[-18,44],fl:[70,70],bl:[60,60],sq:-.22}), block:U({tip:-7,head:6,fa:[88,128],ba:[78,124],hb:.3,fl:[14,0],bl:[-12,0],sq:-.05}),
    cblock:U({tip:2,head:6,fa:[88,128],ba:[78,124],hb:.3,fl:[70,70],bl:[60,60],sq:-.26}), dash:U({tip:20,head:-10,fa:[-34,-20],ba:[-50,-30],fl:[34,20],bl:[-40,-44],sq:.06}),
    backdash:U({tip:-13,head:8,fa:[110,118],ba:[-60,-70],fl:[38,38],bl:[6,-10],sq:-.06}), run:U({tip:24,head:-14,fa:[-40,-24],ba:[-56,-36],fl:[40,20],bl:[-40,-50]}),
    slip:U({tip:9,lean:8,head:4,fa:[40,90],ba:[-20,10],fl:[22,12],bl:[-22,-22],sq:-.16}), land:U({tip:4,fa:[70,60],ba:[-40,-30],fl:[20,14],bl:[-20,-14],sq:-.24}),
    jump:U({tip:-6,fa:[118,128],ba:[-70,-84],fl:[40,40],bl:[20,10],fit:0,dy:-10,sq:.06}), jumpUp:U({tip:2,fa:[60,50],ba:[-40,-30],fl:[6,-4],bl:[-10,-20],fit:0,dy:-10,sq:.15}),
    tuck:U({lean:10,head:10,fa:[74,98],ba:[64,92],hb:.3,fl:[84,84],bl:[76,76],fit:0,sq:-.10}),
    jab:[K({tip:-4,twist:12,lk:-12,fa:[44,138],ba:[0,50],dx:-6,sq:-.03}),K({tip:8,twist:-12,lk:12,fa:[108,102],ba:[-24,20],dx:0,sq:.04}),K({tip:3,fa:[70,100]})],
    straight:BLOW(K({tip:-9,twist:-36,lk:20,fa:[74,100],ba:[-66,-30],dx:-8,sq:-.12}),K({tip:17,yh:5,yc:16,lk:2,fa:[-40,-20],ba:[108,104],hb:.3,fl:[14,4],bl:[-30,-32],dx:0,sq:.07}),K({tip:11,twist:8,lk:-8,fa:[-10,10],ba:[36,92],hb:.55,dx:8,sq:-.08}),.62),
    lkick:BLOW(K({tip:12,fl:[40,-50],fa:[50,90],ba:[0,60],dx:-10,sq:-.20}),K({tip:-31,head:12,fl:[88,88],bl:[-8,-4],fa:[10,40],ba:[-60,-40],dx:31,sq:.08}),K({tip:-8,fl:[40,0],ba:[-30,10],dx:8,sq:-.10}),.56),
    hkick:BLOW(K({tip:10,twist:-66,lk:24,fa:[70,96],ba:[56,90],dx:-12,sq:-.24}),K({tip:-34,twist:-128,lk:30,hf:0,fa:[20,40],ba:[20,40],fl:[6,6],bl:[-10,-10],dx:59,sq:.06}),K({tip:-10,twist:-108,lk:30,hf:0,fa:[20,40],ba:[20,40],dx:24,sq:-.12}),.68),
    cjab:[K({tip:-2,twist:10,lk:-10,fa:[36,132],ba:[-10,40],fl:[70,70],bl:[60,60],dx:-4,sq:-.27}),K({tip:9,twist:-16,lk:10,fa:[94,104],ba:[-44,-20],fl:[64,64],bl:[56,56],dx:-12,sq:-.17}),K({tip:3,fa:[70,104],ba:[-24,24],fl:[68,68],bl:[60,60],dx:-2,sq:-.24})],
    cupper:BLOW(K({tip:12,twist:10,fa:[-20,10],ba:[-20,20],fl:[66,66],bl:[56,56],sq:-.32}),K({tip:-10,head:-8,twist:-26,fa:[146,156],ba:[-62,-60],fl:[8,2],bl:[-14,-18],dx:18,sq:.20}),K({tip:-2,twist:-10,fa:[116,128],ba:[-50,-40],dx:4,sq:-.14}),.6),
    cshort:[K({tip:10,fl:[60,-30],bl:[50,50],fa:[58,88],ba:[18,60],sq:-.28,dx:-8}),K({tip:-27,head:12,fl:[89,89],bl:[66,66],fa:[20,40],ba:[-54,-44],dx:16,sq:-.14}),K({tip:-8,head:4,fl:[74,74],bl:[62,62],fa:[40,66],ba:[-16,20],dx:6,sq:-.25})],
    sweep:[K({tip:8,twist:-60,lk:24,fa:[70,96],ba:[56,90],dx:-12,sq:-.20}),K({tip:-14,twist:-126,lk:30,hf:0,fa:[20,40],ba:[20,40],fl:[76,76],bl:[68,68],dx:50,sq:-.27}),K({tip:4,twist:-112,lk:28,fa:[50,60],ba:[50,60],fl:[72,72],bl:[68,68],dx:38,sq:-.18})],
    lunge:BLOW(K({tip:-12,fa:[-50,-30],ba:[-66,-46],fl:[26,0],bl:[-12,-10],dx:-12,sq:-.22}),K({tip:32,head:-18,yh:5,yc:14,fa:[116,108],ba:[104,96],hb:.3,fl:[14,4],bl:[-50,-54],dx:0,dy:-7,sq:.12}),K({tip:18,head:-8,yc:8,fa:[80,70],ba:[40,88],hb:.55,dx:6,sq:-.18}),.66),
    roundhouse:TK(K({tip:7,twist:28,lk:-10,fa:[50,80],ba:[20,60],sq:-.22}),K({tip:5,twist:325,fa:[98,96],ba:[-72,-76],fl:[16,10],bl:[-18,-22],dx:2,sq:.12}),[[.3,0],[.58,K({tip:7,twist:86,lk:-6,fa:[66,78],ba:[-40,-40],sq:.12})],[1,1],[2,K({tip:5,twist:350,fa:[98,96],ba:[-72,-76],fl:[16,10],bl:[-18,-22],dx:2,sq:.10})],[2.45,K({tip:4,twist:640,fa:[84,80],ba:[-60,-60],sq:-.04})],[2.75,K({tip:3,twist:726,fa:[66,84],ba:[-36,0],sq:-.10})]],{end:{twist:720}}),
    stepknee:BLOW(K({tip:-12,fa:[20,50],ba:[-10,20],fl:[30,0],dx:-8,sq:-.16}),K({tip:27,head:-4,fa:[-44,-24],ba:[-60,-40],fl:[20,10],bl:[-34,-36],dx:10,sq:.10}),K({tip:14,fa:[10,30],ba:[-20,0],dx:8,sq:-.10}),.56),
    crush:BLOW(K({tip:-15,head:-4,fa:[158,166],ba:[200,192],fl:[20,6],bl:[-10,-6],dx:-8,sq:.16}),K({tip:27,head:-10,yh:5,yc:14,fa:[116,104],ba:[110,98],hb:.3,fl:[14,6],bl:[-36,-38],dx:-14,sq:-.18}),K({tip:20,yc:6,fa:[74,56],ba:[44,84],hb:.55,dx:0,sq:-.24}),.74),
    hop:BLOW(K({tip:10,fa:[-20,0],ba:[-40,-20],sq:-.32}),K({tip:-24,head:4,fa:[134,146],ba:[-70,-84],fl:[44,44],bl:[20,10],dy:-38,dx:38,sq:.18}),K({tip:2,fa:[90,90],ba:[-60,-60],dx:8,sq:-.26}),.62),
    ajab:[K({fa:[60,140],fl:[30,30],bl:[10,0],fit:0,dy:-12}),K({tip:8,dx:-22,fa:[112,108],ba:[-60,-60],fl:[20,10],bl:[-10,-20],fit:0,dy:-12,sq:.05})],
    astraight:[K({tip:-14,fa:[150,160],ba:[206,196],fl:[30,30],bl:[10,0],fit:0,dy:-12,sq:.08}),K({tip:38,yc:14,dx:-10,head:-18,fa:[100,88],ba:[92,82],hb:.35,fl:[0,-10],bl:[-20,-30],fit:0,dy:-12,sq:-.06})],
    akick:[K({tip:6,fl:[60,-20],bl:[50,-30],fit:0,dy:-12,sq:-.10}),K({tip:-22,head:10,fa:[-20,0],ba:[-60,-50],fl:[62,62],bl:[54,54],fit:0,dy:-12,dx:8,sq:.08})],
    ahkick:[K({tip:6,twist:-70,lk:24,fl:[70,70],bl:[60,60],fa:[70,96],ba:[56,90],fit:0,dy:-16,sq:-.12}),K({tip:-40,twist:-128,lk:30,hf:0,fa:[20,40],ba:[20,40],fl:[66,66],bl:[58,58],fit:0,dy:-16,dx:44,sq:.05})],
    wakekick:BLOW(K({tip:10,fa:[-20,0],ba:[-40,-20],fl:[60,60],bl:[50,50],sq:-.32}),K({tip:-22,head:4,fa:[-50,-40],ba:[-66,-50],fl:[30,20],bl:[-14,-18],dx:51,sq:.14}),K({tip:-6,dx:12,ba:[-40,-10],sq:-.12}),.62),
    bump:[K({tip:14,fa:[70,60],ba:[40,40],bl:[-20,-20],dx:-12,sq:-.10}),K({tip:-25,head:2,fa:[-46,-30],ba:[-66,-50],fl:[26,20],bl:[-20,-26],dx:56,sq:-.04}),K({tip:-10,fa:[10,30],ba:[-40,-20],dx:32,sq:.08})],
    shove:[K({tip:-8,fa:[60,130],ba:[44,126],dx:-4,sq:-.10}),K({tip:18,head:-8,yh:5,yc:14,fa:[108,104],ba:[102,98],hb:.3,bl:[-30,-30],dx:0,sq:.05}),K({tip:8,yc:6,fa:[70,80],ba:[60,66],hb:.2,dx:4})],
    grab:[K({tip:-8,fa:[92,92],ba:[-70,-76],hb:.4,dx:-2,sq:.07}),K({tip:12,head:-2,yh:5,yc:14,fa:[88,104],ba:[80,100],hb:.3,dx:4,sq:-.06})],
    throwSwing:U({tip:-5,head:4,lk:28,fa:[104,112],ba:[-70,-76],hb:.3,fl:[14,8],bl:[-10,-4],sq:.14}),
    upper:BLOW(K({tip:10,twist:8,fa:[-10,20],ba:[-20,10],sq:.10}),K({tip:-8,head:-6,twist:-26,fa:[150,160],ba:[-66,-70],fl:[-4,-10],bl:[-20,-28],fit:0,dx:10,dy:-12,sq:.20}),K({tip:-2,twist:-10,fa:[116,128],ba:[-60,-60],fl:[20,16],bl:[0,-6],fit:0,dy:-10,sq:.04}),.3),
    fireball:[K({tip:-10,twist:-24,fa:[30,100],ba:[-30,40],dx:-6,sq:-.12}),K({tip:12,yh:5,yc:16,fa:[100,96],ba:[92,90],hb:.3,bl:[-22,-22],dx:10,sq:.07}),K({tip:4,yc:8,fa:[66,70],ba:[54,60],hb:.15,sq:-.04})],
    rushpunch:[K({tip:12,twist:-90,lk:24,fa:[70,96],ba:[56,90],dx:-10,sq:-.24}),K({tip:-36,twist:-130,lk:30,hf:0,fa:[20,40],ba:[20,40],fl:[26,16],bl:[-26,-30],dx:34,sq:.06}),K({tip:-10,twist:-116,lk:30,dx:14,sq:-.12})],
    flurryA:U({tip:-34,twist:-116,lk:30,hf:0,fa:[20,40],ba:[20,40],dx:44,sq:.04}), flurryB:U({tip:-24,twist:-146,lk:34,hf:0,fa:[20,40],ba:[20,40],dx:46,sq:-.10}),
    flurryC:U({tip:-44,twist:-130,lk:30,hf:0,fa:[20,40],ba:[20,40],fl:[40,40],bl:[30,30],dy:-18,dx:46,sq:.10}), flurryS:U({tip:12,twist:-104,lk:26,fa:[70,96],ba:[56,90],fl:[14,10],bl:[-14,-10],dx:-4,sq:-.32}), flurryD:U({tip:-46,twist:-128,lk:34,hf:0,fa:[20,40],ba:[20,40],fl:[50,50],bl:[40,40],dy:-20,dx:52,sq:.14}),
    flurryW:U({tip:-4,twist:-126,lk:30,fa:[60,90],ba:[50,84],dx:12,sq:-.18}),
    squish:BLOW(K({tip:6,head:8,fa:[84,128],ba:[66,128],fl:[66,66],bl:[56,56],sq:-.34}),K({tip:-14,fa:[124,134],ba:[-70,-84],fl:[14,8],bl:[-16,-18],dx:61,sq:.20}),K({fa:[80,80],ba:[-50,-50],dx:14,sq:-.16}),.8),
    superPose:U({tip:-10,head:-4,fa:[134,142],ba:[-146,-156],fl:[14,6],bl:[-16,-10],sq:.12}), hitHigh:U({tip:-13,head:-6,fa:[30,20],ba:[-50,-56],fl:[20,14],bl:[-4,-4],dx:-8,sq:.06}),
    hitLow:U({lean:8,tip:14,head:10,fa:[50,60],ba:[40,50],dx:-8,sq:-.14}), hitGut:U({lean:12,tip:14,head:4,fa:[84,78],ba:[74,70],fl:[24,20],bl:[0,0],dx:-16,sq:-.20}),
    hitHard:U({tip:-24,head:-8,fa:[70,90],ba:[-66,-80],hb:.3,fl:[34,30],bl:[-4,-10],dx:-14,sq:.10}), hitLeg:U({tip:16,head:4,fa:[70,60],ba:[-50,-40],fl:[-20,-30],bl:[-10,-10],dx:-6,sq:-.08}),
    hitCrouch:U({tip:-16,head:-8,fa:[50,40],ba:[-50,-50],fl:[74,74],bl:[66,66],dx:-6,sq:-.30}), crumple:U({lean:14,tip:30,head:20,fa:[30,20],ba:[10,10],fl:[60,60],bl:[50,50],sq:-.24}),
    splat:U({tip:-6,head:-10,dy:-12,fa:[110,120],ba:[-70,-84],hb:.3,fl:[26,26],bl:[-26,-26],fit:0,sq:.14}), juggle:U({tip:-38,head:2,dy:-8,fa:[112,122],ba:[72,92],hb:.3,fl:[40,44],bl:[16,18],fit:0,sq:.08}),
    spun:U({tip:-12,dy:-14,fa:[96,100],ba:[84,92],hb:-.7,hf:-.3,fl:[40,44],bl:[10,12],fit:0,sq:.06}), down:U({tip:-84,fa:[60,30],ba:[40,16],hf:.6,hb:.6,fl:[18,18],bl:[-4,-4],sq:-.10}),
    getup:U({tip:20,head:-6,fa:[-10,0],ba:[-40,-24],fl:[40,40],bl:[10,10],sq:-.28}), lose:U({lean:12,tip:8,head:20,fa:[14,8],ba:[6,2],fl:[74,74],bl:[66,66],sq:-.16}),
    win:U({tip:-7,head:-4,fa:[140,150],ba:[-148,-158],fl:[14,4],bl:[-14,-4],sq:.10}), winB:U({tip:2,fa:[112,120],ba:[-128,-138],fl:[20,12],bl:[-20,-12],sq:-.20}),
    knee:[K({tip:10,twist:-70,lk:24,fa:[70,96],ba:[56,90],fl:[50,50],bl:[40,40],dx:-6,sq:-.28}),K({tip:-44,twist:-126,lk:34,hf:0,fa:[20,40],ba:[20,40],fl:[50,50],bl:[40,40],fit:0,dy:-14,dx:20,sq:.07})],
    taunt:U({tip:-4,twist:-14,rl:4,fa:[118,152],ba:[-30,10],lk:-2,sq:.05}), tauntB:U({tip:2,twist:-14,rl:-2,fa:[106,104],ba:[-24,16],lk:-2,sq:-.04}),
    airUp:U({tip:-36,head:-6,dy:-9,fa:[108,118],ba:[60,80],hb:.4,fl:[36,40],bl:[14,16],fit:0,sq:.10}),
    airFall:U({tip:-84,head:10,dy:-11,fa:[112,122],ba:[76,96],hb:.35,fl:[60,62],bl:[36,38],fit:0,sq:.04}),
    slap:U({tip:-88,head:6,dy:-11,fa:[100,70],ba:[50,20],hb:.7,fl:[50,50],bl:[24,24],fit:0,sq:-.30}),
    up1:U({tip:-66,head:20,fa:[104,112],ba:[74,90],hb:.4,fl:[86,86],bl:[74,74],sq:-.08}),
    up2:U({tip:4,head:4,fa:[96,88],ba:[70,76],hb:.4,fl:[74,74],bl:[64,64],sq:-.30}),
    hitUp:U({tip:-22,head:-14,fa:[112,126],ba:[-64,-76],hb:.3,fl:[24,20],bl:[-6,-10],dx:-6,sq:.18}),
    stanceB:U({lean:2,tip:3,rl:3,lk:-7,sd:-2,fa:[60,100],ba:[-16,52],sq:.02}),
  },
  };
}
