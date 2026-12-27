# Design

The numbers are the show. An effect stays only if it helps the player understand the result.

| Effect           | Where                         | Why                                |
| ---------------- | ----------------------------- | ---------------------------------- |
| OLED black       | Whole app                     | Makes the profit figures stand out |
| Bento grid       | Dashboard and results         | Shows related answers side by side |
| Spring motion    | Cards, bars and slider thumbs | Makes changes easy to follow       |
| Animated numbers | Profit figures                | Shows how much a result changed    |
| Skeleton loading | While waiting for the engine  | Avoids a blank screen              |

All motion stops when the `prefers-reduced-motion` setting is on.

**Color:** each strategy keeps one color everywhere: orange for you, blue for the Compass, green for max leads. The three were checked for color-blind readers, and every one also has a text label.

## Left out on purpose

- **Fake purchase popups, fake visitor counts and exit warnings:** they mislead people.
- **3D objects, fluid, particles, glitch and liquid metal:** they slow the demo and distract from the numbers.
- **Sound and gesture control:** they are unreliable in an interview room.
