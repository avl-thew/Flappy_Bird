from kivy.app import App
from kivy.uix.widget import Widget
from kivy.properties import ObjectProperty, NumericProperty
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.clock import Clock
from pipe import Pipe
from random import randint


class Background(Widget):
    cloud_texture = ObjectProperty(None)
    floor_texture = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.cloud_texture = Image(source="cloud.png").texture
        self.cloud_texture.wrap = 'repeat'
        self.cloud_texture.uvsize = (Window.width / self.cloud_texture.width, -1)

        self.floor_texture = Image(source="floor1.png").texture
        self.floor_texture.wrap = 'repeat'
        self.floor_texture.uvsize = (Window.width / self.floor_texture.width, -1)

    def on_size(self, *args):
        self.cloud_texture.uvsize = (self.width / self.cloud_texture.width, -1)
        self.floor_texture.uvsize = (self.width / self.floor_texture.width, -1)

    def scroll_textures(self, time_passed):
        self.cloud_texture.uvpos = ((self.cloud_texture.uvpos[0] + time_passed/2.0) % Window.width, self.cloud_texture.uvpos[1])
        self.floor_texture.uvpos = ((self.floor_texture.uvpos[0] + time_passed) % Window.width, self.floor_texture.uvpos[1])
        
        texture = self.property('cloud_texture')
        texture.dispatch(self)
        texture = self.property('floor_texture')
        texture.dispatch(self)


class Bird(Image):
    velocity = NumericProperty(0)

    def jump(self):
        """Выполнить прыжок"""
        self.velocity = 150
        # Сразу ставим картинку взлета при прыжке
        self.source = "bird2.png"

    def on_touch_down(self, touch):
        # Если нажали на птицу (или в любом месте, если убрать проверку collide_point)
        self.jump()
        super().on_touch_down(touch)

    def on_touch_up(self, touch):
        # Убрали смену source здесь, чтобы не конфликтовало с логикой полета
        super().on_touch_up(touch)


class MainApp(App):
    pipes = []
    GRAVITY = 300
    was_colliding = False
    COLLISION_TOLERANCE = 15

    def move_bird(self, time_passed):
        bird = self.root.ids.bird
        
        # Движение и гравитация
        bird.y = bird.y + bird.velocity * time_passed
        bird.velocity = bird.velocity - self.GRAVITY * time_passed
        
        # 🔥 ЛОГИКА СМЕНЫ КАДРОВ
        # Если скорость положительная (летим вверх) -> bird2.png
        # Если скорость отрицательная (падаем вниз) -> bird1.png
        if bird.velocity > 0:
            bird.source = "bird2.png"
        else:
            bird.source = "bird1.png"
        
        self.check_collision()

    def check_collision(self):
        bird = self.root.ids.bird
        is_colliding = False
        
        for pipe in self.pipes:
            if pipe.collide_widget(bird):
                is_colliding = True
                if bird.y < (pipe.pipe_center - pipe.GAP_SIZE/2.0) - self.COLLISION_TOLERANCE:
                    self.game_over()
                if bird.top > (pipe.pipe_center + pipe.GAP_SIZE/2.0) + self.COLLISION_TOLERANCE:
                    self.game_over()
        
        if bird.y < 96:
            self.game_over()
        if bird.top > Window.height:
            self.game_over()

        if self.was_colliding and not is_colliding:
            self.root.ids.score.text = str(int(self.root.ids.score.text) + 1)
        self.was_colliding = is_colliding

    def game_over(self):
        Window.unbind(on_key_down=self.on_key_down)
        
        bird = self.root.ids.bird
        bird.pos = (20, (self.root.height - 96) / 2.0)
        bird.velocity = 0
        bird.source = "bird1.png"  # Сброс на спокойную картинку
        
        for pipe in self.pipes:
            self.root.remove_widget(pipe)
        self.pipes = []
        
        if hasattr(self, 'frames'):
            self.frames.cancel()
        
        self.root.ids.start_button.disabled = False
        self.root.ids.start_button.opacity = 1

    def next_frame(self, time_passed):
        self.move_bird(time_passed)
        self.move_pipes(time_passed)
        self.root.ids.background.scroll_textures(time_passed)

    def start_game(self):
        self.root.ids.score.text = "0"
        self.was_colliding = False
        self.pipes = []
        
        bird = self.root.ids.bird
        bird.pos = (20, (self.root.height - 96) / 2.0)
        bird.velocity = 0
        bird.source = "bird1.png"
        
        Window.bind(on_key_down=self.on_key_down)
        
        self.frames = Clock.schedule_interval(self.next_frame, 1/60.)

        num_pipes = 5
        distance_between_pipes = Window.width / (num_pipes - 1)
        for i in range(num_pipes):
            pipe = Pipe()
            pipe.pipe_center = randint(96 + 100, self.root.height - 100)
            pipe.size_hint = (None, None)
            pipe.pos = (Window.width + i * distance_between_pipes, 96)
            pipe.size = (64, self.root.height - 96)

            self.pipes.append(pipe)
            self.root.add_widget(pipe)

    def move_pipes(self, time_passed):
        if not self.pipes:
            return
            
        for pipe in self.pipes:
            pipe.x -= time_passed * 100

        num_pipes = 5
        distance_between_pipes = Window.width / (num_pipes - 1)
        pipe_xs = [pipe.x for pipe in self.pipes]
        right_most_x = max(pipe_xs)
        
        if right_most_x <= Window.width - distance_between_pipes:
            most_left_pipe = self.pipes[pipe_xs.index(min(pipe_xs))]
            most_left_pipe.x = Window.width

    def on_key_down(self, window, key, scancode, codepoint, modifiers):
        if key == 32 or codepoint == 'spacebar':
            bird = self.root.ids.bird
            bird.jump()
            return True
        return False


if __name__ == '__main__':
    MainApp().run()