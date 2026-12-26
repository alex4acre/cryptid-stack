# Cryptid Stack

A falling-block game for one or two players on [Arcade Box](https://github.com/alex4acre/arcade-box).

- **Team up:** one wide board and one score. Both players can go anywhere.
- **Compete:** a board each, getting faster. The last one still stacking wins.

Now and then a cryptid drops by to mess things up, after a short warning:

- **Bigfoot** stomps a junk row up from below.
- **Mothman** turns the lights out.
- **Chupacabra** eats some blocks.
- **Jersey Devil** blows the falling pieces sideways.
- **Kraken** slides the lowest rows around.

Set `VISITS = False` in `settings.py` to turn them off.

Stick: move. A: turn. Hold Down: faster.
The menu button (- or +): pause.
On controllers that have them, X turns the other way and Y pauses too.

Change speeds, points and board sizes in `settings.py`.
Test the rules with `python3 -m unittest discover -s tests`.
