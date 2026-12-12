from manim import *
import numpy as np

night_mode = False

# canvas information
config = {
    "background_color": BLACK if night_mode else WHITE,
    "text_font": "Chalkboard SE",
    "text_color": WHITE if night_mode else BLACK,
    "arrow_color": GRAY,
    "arrow_stroke_width": 2,
    "box_stroke_width": 2,
    "frame_width": 10,
    "frame_height": 5,
}

class TokenEmbeddingDemo(Scene):
    def construct(self):
        self.camera.background_color = config["background_color"]
        self.camera.frame_width = config["frame_width"]
        self.camera.frame_height = config["frame_height"]
        Text.set_default(color=config["text_color"], font=config["text_font"])

        # Demo query
        query = "Switch is not receiving power"
        tokens = query.split()

        # Query text
        query_words = VGroup(
            *[Text(token, font_size=32, font=config["text_font"], color=config["text_color"]) for token in tokens]
        )
        query_words.arrange(RIGHT, buff=0.25)
        query_words.shift(UP * 2)
        self.play(LaggedStart(*[Write(word) for word in query_words], lag_ratio=0.1))
        self.wait(1)

        token_boxes = VGroup()
        for token in tokens:
            box = VGroup(
                RoundedRectangle(
                    width=max(1.2, len(token) * 0.18 + 0.5),
                    height=0.6,
                    corner_radius=0.1,
                    stroke_color=BLACK,
                    stroke_opacity=1.0,
                    stroke_width=config["box_stroke_width"],
                    fill_color=YELLOW,
                    fill_opacity=0.85,
                ),
                Text(token, font_size=24, font=config["text_font"], color=BLACK),
            )

            token_boxes.add(box)

        token_boxes.arrange(RIGHT, buff=0.3)
        token_boxes.shift(UP * 0.5)

        self.play(
            LaggedStart(
                *[
                    AnimationGroup(
                        ReplacementTransform(word, box[1]),
                        Create(box[0]),
                        # self.bring_to_front(box[1])
                    )
                    for word, box in zip(query_words, token_boxes)
                ],
                lag_ratio=0.15,
            )
        )

        self.bring_to_front(*[box[1] for box in token_boxes])

        # Generate mock embeddings
        vectors = []
        vector_groups = VGroup()

        for _ in tokens:
            vec = np.round(np.random.uniform(-1, 1, 4), 2)
            vectors.append(vec)

        for token_box, vec in zip(token_boxes, vectors):
            rows = r"\\".join([f"{val:+.2f}" for val in vec])
            vec_tex = MathTex(
                r"\left[\begin{matrix}" + rows + r"\end{matrix}\right]",
                color=config["text_color"],
                font_size=20,
            )
            vec_tex.next_to(token_box, DOWN, buff=1.0)
            vector_groups.add(vec_tex)

        arrows = VGroup()
        for token_box, vec_text in zip(token_boxes, vector_groups):
            arrow = Arrow(
                token_box.get_bottom(),
                vec_text.get_top(),
                buff=0.1,
                stroke_width=config["arrow_stroke_width"],
                color=config["arrow_color"],
            )
            arrows.add(arrow)

        self.play(
            LaggedStart(
                *[
                    AnimationGroup(
                        GrowArrow(arrow),
                        FadeIn(vec_text),
                    )
                    for arrow, vec_text in zip(arrows, vector_groups)
                ],
                lag_ratio=0.2,
            )
        )

        self.wait(2)