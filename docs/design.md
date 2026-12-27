# Design

The numbers are the show. An effect stays only if it helps the player understand the result.

## Effects we will use

| Effect                        | Where                        | Why                                |
| ----------------------------- | ---------------------------- | ---------------------------------- |
| OLED black                    | Whole app                    | Makes the profit figures stand out |
| Bento grid                    | Game screen                  | Shows five areas at a glance       |
| Negative space                | Whole app                    | Keeps attention on one decision    |
| Spring physics                | Sliders and result bars      | Makes budget changes feel direct   |
| Micro-interactions            | Buttons and sliders          | Confirms every action              |
| Kinetic typography            | Final profit reveal          | Builds one memorable moment        |
| Skeleton loading              | While the simulation runs    | Avoids a blank screen              |
| Aurora gradient (very subtle) | Behind the final result only | Marks the end of the game          |

All motion respects the `prefers-reduced-motion` setting.

## Effects we will not use

- **Fake purchase popups, fake visitor counts and exit warnings:** they mislead people.
- **3D objects, fluid, particles, glitch and liquid metal:** they slow the demo and distract from the numbers.
- **Sound and gesture control:** they are unreliable in an interview room.
