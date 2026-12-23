# Caught Red-Pawed: The Guilty Dog Christmas Picture

[![make.fun bounty](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![make.fun rank](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/lightxa/makefun-u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d-v1/rank.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![make.fun reward](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/lightxa/makefun-u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d-v1/reward.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)

One funny picture for the make.fun bounty: a dog caught red-handed beside
the ruined Christmas dinner, trying very hard to look innocent.

The scene is an original cartoon drawn entirely in code with Pillow, no
external assets and no AI image files. A wide-eyed dog with flattened ears,
a crooked halo, gravy on its chin and a clenched innocent grin sits beside
the demolished turkey on a broken platter, still clutching the missing
drumstick behind its raised "who, me?" paw. Cranberry and gravy paw prints
lead straight to it, the tablecloth is sliding off the table, peas and
carrots are scattered over the rug, and the cat on the table is pointing at
the culprit. The caption delivers the dog's defence: "IT WAS THE CAT."

## Run

Requires Python 3 and Pillow.

```sh
pip install Pillow
python3 main.py
```

The program draws the scene at 2x supersample, downscales it to exactly
1024x1024, and writes `output/entry.png` (plus `/output/entry.png` when
that directory is writable). It validates the dimensions and that the file
is at most 1 MiB before exiting.

## License

MIT. See [LICENSE](LICENSE).
