# Requests from style_boxing (JIPITY)
1. src3d/actor.js or js/fighter.js (body): the boxes of Cross, Lead Hook and Ankle Hook reach 64 to 92 cm past the glove (long arms are in his rules). At the far end of the range the glove stops short of the man. A small visual slide (dx up to +25 cm in the last 4 start-up frames, scaled by the distance to the foe) would close most of it for every style.
2. js/moves.js, name only: cHK of boxing still shows as "Sweep". "Ankle Hook" fits what he does.
3. Impact burst (src3d/index.js): snap it to the striking glove (f21L / f21R) when within .5 m. It covers the glove on the first hit-stop frames.
