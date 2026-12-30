# Cryptid Stack

A falling-block game for one to three players on [Arcade Box](https://github.com/alex4acre/arcade-box).

- **Team up:** one wide board and one score. Up to three players, who can all go anywhere. The board grows when a third joins.
- **Compete:** for two. A board each, getting faster. The last one still stacking wins.

Most pieces are plain blocks. About one in five is a cryptid, which has a face and its own trick:

- **Mothman** flashes in and out while it falls.
- **Bigfoot** gives you a moment to aim, then drops hard and squashes the gaps below him.
- **Yeti** keeps sliding when you push it, until you push back.
- **Jersey Devil** flaps left and right.
- **Chupacabra** eats a few blocks around the spot where it lands.
- **Kraken** makes waves that slide the rows it lands in.
- **Lake Monster** dives under other blocks into the deepest gap it fits.

`CRYPTID_ONE_IN` in `settings.py` says how often they come. 0 turns them off.

Stick: move. A: turn. Hold Down: faster.
The menu button (- or +): pause.
On controllers that have them, X turns the other way and Y pauses too.

Change speeds, points and board sizes in `settings.py`.
Test the rules with `python3 -m unittest discover -s tests`.
