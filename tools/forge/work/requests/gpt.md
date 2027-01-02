
## bake.POST gets places on the coarse mesh (bake.py, lead)
`pos` handed to bake.POST comes from the thin game mesh (`W = run('EMIT', None, 1, False, 0)`), the marks of plates.py lie on the detailed twin. On round plates they are 2 to 8 mm apart, so panel(), groove() and mark() vanish there without a word.
I correct it for Jipity alone in tools/forge/gpt.py (`on_detail(parts)`: moves every texel onto the twin along its normal, then calls plates.post). Claudius (claude.py), Seekdeep and Grokium (grok.py) very likely lose marks the same way: `bake.POST = on_detail(parts)` after the budget is all that is needed.
