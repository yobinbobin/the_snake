"""Игра «Изгиб Питона»: управление змейкой на клеточном поле."""

from collections.abc import Iterable
from random import choice

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)
TURNS = {
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}
ALL_CELLS = frozenset(
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
)

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 20

Position = tuple[int, int]
Color = tuple[int, int, int]

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс объектов игрового поля."""

    def __init__(self) -> None:
        """Задать начальную позицию и цвет игрового объекта."""
        self.position = CENTER
        self.body_color: Color | None = None

    def draw(self) -> None:
        """Определить интерфейс отрисовки для дочерних классов."""
        pass

    def draw_cell(self, position: Position) -> None:
        """Нарисовать одну ячейку цветом объекта и добавить рамку."""
        if self.body_color is None:
            return
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко, которое появляется только в свободной клетке."""

    def __init__(self, occupied: Iterable[Position] = ()) -> None:
        """Задать цвет и выбрать начальную свободную позицию."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position(occupied)

    def randomize_position(self, occupied: Iterable[Position] = ()) -> None:
        """Выбрать случайную клетку вне переданных занятых позиций."""
        free_cells = ALL_CELLS.difference(occupied)
        if not free_cells:
            raise ValueError('На игровом поле нет свободных клеток.')
        self.position = choice(tuple(free_cells))

    def draw(self) -> None:
        """Нарисовать яблоко на игровой поверхности."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Змейка с движением по сетке, ростом и сбросом состояния."""

    def __init__(self) -> None:
        """Создать змейку длиной один сегмент, направленную вправо."""
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.reset(RIGHT)

    def reset(self, direction: Position | None = None) -> None:
        """Вернуть змейку в центр и выбрать направление нового раунда."""
        self.length = 1
        self.position = CENTER
        self.positions = [CENTER]
        self.direction = direction if direction else choice(DIRECTIONS)
        self.next_direction: Position | None = None
        self.last: Position | None = None

    def get_head_position(self) -> Position:
        """Вернуть координаты головы змейки."""
        return self.positions[0]

    def update_direction(self) -> None:
        """Применить выбранное игроком направление движения."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self) -> None:
        """Переместить змейку на клетку с переходом через границы поля."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        self.position = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, self.position)
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def grow(self) -> None:
        """Увеличить длину, сохранив хвост текущего шага движения."""
        self.length += 1
        if self.last is not None:
            self.positions.append(self.last)
            self.last = None

    def draw(self) -> None:
        """Стереть исчезнувший хвост и нарисовать новую голову."""
        if self.last is not None:
            rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)
        self.draw_cell(self.get_head_position())


def handle_keys(game_object: Snake) -> None:
    """Обработать стрелки и закрытие окна без разворота назад."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            direction = TURNS.get((event.key, game_object.direction))
            if direction is not None:
                game_object.next_direction = direction


def main() -> None:
    """Запустить игру и обновлять её состояние до закрытия окна."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)
    screen.fill(BOARD_BACKGROUND_COLOR)
    snake.draw()
    apple.draw()
    pygame.display.update()

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()
        head = snake.get_head_position()

        if head in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)
        elif head == apple.position:
            snake.grow()
            if snake.length == len(ALL_CELLS):
                # Всё поле заполнено: начать новый раунд без зависания.
                snake.reset()
                screen.fill(BOARD_BACKGROUND_COLOR)
            apple.randomize_position(snake.positions)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
