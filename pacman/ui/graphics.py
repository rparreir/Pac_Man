"""Graphics layer of the game: window, images, text and keyboard.

This is the only module in the project that imports pygame. Every method of
``Graphics`` uses only pygame functions that have a MiniLibX (MLX)
equivalent:

    Graphics        pygame                        MLX
    --------------  ----------------------------  ---------------------------
    __init__        init, display.Info,           mlx_init,
                    display.set_mode,             mlx_get_screen_size,
                    display.set_caption           mlx_new_window
    put_pixel       Surface.set_at                write to mlx_get_data_addr
    draw_rectangle  put_pixel in a loop           mlx_pixel_put in a loop
    load_image      image.load                    mlx_png_file_to_image
    put_image       Surface.blit                  mlx_put_image_to_window
    put_string      font.Font, Font.render        mlx_string_put
    key_input       event.get (QUIT, KEYDOWN)     mlx_hook
    next_frame      display.flip, Clock.tick      mlx_loop (one frame)
"""
import pygame
import sys

from pacman.ui.ui_const import MAIN_BACKGROUND_COLOR, MAIN_SCANLINE_COLOR


class GraphicsError(Exception):
    """Raised when the window cannot open or an image cannot be loaded."""


class Graphics:
    """Game window and drawing operations, in the style of the MLX.

    Attributes:
        screen: The window surface where everything is drawn.
        font: The font used by put_string.
        clock: The clock that keeps the game at ~60 FPS.
        w: Screen width in pixels.
        h: Screen height in pixels.
    """

    def __init__(self) -> None:
        """Start pygame and open a window almost as large as the screen."""
        pygame.init()
        pygame.display.set_caption("PAC-MAN")
        info = pygame.display.Info()
        self.clock = pygame.time.Clock()
        self.w, self.h = info.current_w, info.current_h
        self.screen = pygame.display.set_mode((self.w, self.h))

    def put_pixel(self, image: pygame.Surface, x: int, y: int,
                  color: tuple[int, int, int]) -> None:
        """Paint one pixel of an image.

        Args:
            image: The image (or the screen) to paint on.
            x: Pixel column; 0 is the left edge.
            y: Pixel row; 0 is the top edge.
            color: RGB color, each value from 0 to 255.
        """
        image.set_at((x, y), color)

    def draw_rectangle(self, image: pygame.Surface, x: int,
                       y: int, width: int, height: int,
                       color: tuple[int, int, int]) -> None:
        """Draw a filled rectangle, pixel by pixel.

        Args:
            image: The image (or the screen) to draw on.
            x: Column of the top-left corner.
            y: Row of the top-left corner.
            width: Width in pixels.
            height: Height in pixels.
            color: RGB color, each value from 0 to 255.
        """
        for dy in range(height):
            for dx in range(width):
                self.put_pixel(image, x + dx, y + dy, color)

    def load_image(self, path: str) -> pygame.Surface:
        """Load a PNG image, keeping its transparency.

        Args:
            path: Path to the image file (use ASSETS_DIR / ...).

        Returns:
            The loaded image, ready to draw.

        Raises:
            GraphicsError: If the file is missing or is not a valid image.
        """
        try:
            loaded_image = pygame.image.load(path).convert_alpha()
            return loaded_image
        except (OSError, pygame.error) as exc:
            raise GraphicsError(f"Cannot load image '{path}': {exc}")

    def put_image(self, image: pygame.Surface, x: int, y: int) -> None:
        """Draw an image on the window.

        Args:
            image: The image to draw.
            x: Column of the top-left corner.
            y: Row of the top-left corner.
        """
        self.screen.blit(image, (x, y))

    def put_string(self, x: int, y: int, color: tuple[int, int, int],
                   text: str, size: int = 24) -> None:
        """Write text on the window.

        Args:
            x: Column of the top-left corner.
            y: Row of the top-left corner.
            color: RGB color, each value from 0 to 255.
            text: The text to write.
            size: Font height in pixels (24 by default).
        """
        self.font = pygame.font.Font(None, size)
        text_image = self.font.render(text, True, color)
        self.screen.blit(text_image, (x, y))

    def key_input(self) -> list[str]:
        """Read this frame's events and return the keys as words.

        Arrows and WASD give "up", "down", "left" and "right"; Enter gives
        "enter"; P gives "pause"; Esc gives "back"; the number keys 1 to 6
        give "1" to "6" (the cheats); Backspace gives "backspace"; the
        window close button gives "quit". Every letter key also gives its
        own uppercase letter, so W gives "up" and then "W".
        Call it once per frame, because it empties pygame's event queue.

        Returns:
            The words for the keys pressed since the last frame, in order.
        """
        key_list: list = []

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                key_list.append("quit")
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    key_list.append("back")
                elif event.key in (pygame.K_UP, pygame.K_w):
                    key_list.append("up")
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    key_list.append("down")
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    key_list.append("left")
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    key_list.append("right")
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    key_list.append("enter")
                elif event.key == pygame.K_p:
                    key_list.append("pause")
                elif event.key == pygame.K_1:
                    key_list.append("1")
                elif event.key == pygame.K_2:
                    key_list.append("2")
                elif event.key == pygame.K_3:
                    key_list.append("3")
                elif event.key == pygame.K_4:
                    key_list.append("4")
                elif event.key == pygame.K_5:
                    key_list.append("5")
                elif event.key == pygame.K_6:
                    key_list.append("6")
                elif event.key == pygame.K_7:
                    key_list.append("7")
                elif event.key == pygame.K_8:
                    key_list.append("8")
                elif event.key == pygame.K_9:
                    key_list.append("9")
                elif event.key == pygame.K_0:
                    key_list.append("0")
                elif event.key == pygame.K_SPACE:
                    key_list.append(" ")
                elif event.key == pygame.K_BACKSPACE:
                    key_list.append("backspace")

                if pygame.K_a <= event.key <= pygame.K_z:
                    key_list.append(chr(event.key).upper())

        return key_list

    def next_frame(self) -> None:
        """Show what was drawn and wait for the next frame (~60 FPS)."""
        pygame.display.flip()
        self.clock.tick(60)

    def background_color(self, main_color: tuple,
                         sec_color: tuple) -> pygame.Surface:
        """Create a background image: a plain fill with scanlines.

        Paints one strip, 6 rows high and as wide as the screen, and then
        pastes copies of it down to the bottom of the screen (tiling). This
        is much faster than painting the whole screen pixel by pixel.

        Args:
            main_color: RGB color of the fill.
            sec_color: RGB color of the scanlines.

        Returns:
            A new image the size of the screen.
        """
        width, height = self.screen.get_size()
        image = pygame.Surface((width, 6))
        self.draw_rectangle(image, 0, 0, width, 6, main_color)
        self.draw_rectangle(image, 0, 0, width, 2, sec_color)
        for y in range(0, height, 6):
            self.put_image(image, 0, y)
        return self.screen.copy()

    def run(self) -> None:
        """TEMPORARY: demo to test the window by hand."""
        try:
            running = True
            bg = self.background_color(MAIN_BACKGROUND_COLOR,
                                       MAIN_SCANLINE_COLOR)
            self.next_frame()
            while running:
                self.put_image(bg, 0, 0)
                for key in self.key_input():
                    if key == "quit":
                        running = False
                    else:
                        print(key)
                self.next_frame()
            pygame.quit()
        except KeyboardInterrupt:
            print("\nGame interrupted by the Player")
            pygame.quit()
        except GraphicsError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            pygame.quit()
            sys.exit(1)
