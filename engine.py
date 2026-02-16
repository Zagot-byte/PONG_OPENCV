"""
Game Engine Module
==================
Core Pong game logic and state management.
This is the ONLY component allowed to modify game state.
"""
import random
import pygame
from intent import PaddleIntent
from flag import reconstruct_flag


class GameEngine:
    """
    Core Pong game logic and state management.
    This is the ONLY component allowed to modify game state.
    """
    
    # Screen dimensions
    WIDTH = 800
    HEIGHT = 600
    
    # Game objects
    PADDLE_WIDTH = 15
    PADDLE_HEIGHT = 100
    BALL_SIZE = 15
    
    # Game settings
    BALL_SPEED = 12
    AI_SPEED = 5
    WIN_SCORE = 11     # Player needs 10 to win and get flag
    AI_WIN_SCORE = 8    # AI wins at 5 points
    
    # Colors for visual feedback
    COLOR_HAND_DETECTED = (0, 255, 100)    # Bright green
    COLOR_NO_HAND = (100, 100, 100)        # Gray
    COLOR_ARROW = (255, 255, 255)          # White arrows
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption("Pong")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 74)
        self.small_font = pygame.font.Font(None, 36)
        
        # Hand tracking visual feedback
        self.hand_detected = False
        self.movement_direction = 0  # -1 up, 0 still, 1 down
        
        self.reset_game()
    
    def reset_game(self):
        """Initialize/reset game state."""
        # Player paddle (LEFT side)
        self.player_y = self.HEIGHT // 2 - self.PADDLE_HEIGHT // 2
        
        # AI paddle (RIGHT side)  
        self.ai_y = self.HEIGHT // 2 - self.PADDLE_HEIGHT // 2
        
        # Ball
        self.ball_x = self.WIDTH // 2
        self.ball_y = self.HEIGHT // 2
        self.ball_dx = self.BALL_SPEED
        self.ball_dy = self.BALL_SPEED // 2
        
        # Scores
        self.player_score = 0
        self.ai_score = 0
        
        # Game state
        self.game_won = False
        self.game_lost = False  # AI won
        self.game_active = True
    
    def set_hand_feedback(self, detected: bool, direction: int):
        """Update hand tracking visual feedback state."""
        self.hand_detected = detected
        self.movement_direction = direction
        
    def apply_paddle_intent(self, intent: PaddleIntent):
        """
        Apply validated paddle movement intent.
        Game engine is sole authority on actual movement.
        """
        if not self.game_active or self.game_won:
            return
            
        if not intent.should_move:
            return  # Paddle freezes when hand not detected
        
        # Convert normalized position to screen coordinates
        target_y = int(intent.target_y_ratio * (self.HEIGHT - self.PADDLE_HEIGHT))
        
        # Clamp to screen bounds
        self.player_y = max(0, min(self.HEIGHT - self.PADDLE_HEIGHT, target_y))
    
    def update_ai(self):
        """Simple AI paddle tracking."""
        if not self.game_active or self.game_won:
            return
            
        # AI tracks ball position
        ai_center = self.ai_y + self.PADDLE_HEIGHT // 2
        
        if ai_center < self.ball_y - 20:
            self.ai_y += self.AI_SPEED
        elif ai_center > self.ball_y + 20:
            self.ai_y -= self.AI_SPEED
        
        # Clamp AI paddle to bounds
        self.ai_y = max(0, min(self.HEIGHT - self.PADDLE_HEIGHT, self.ai_y))
    
    def update_ball(self):
        """Update ball physics with deterministic behavior."""
        if not self.game_active or self.game_won:
            return
        
        # Move ball
        self.ball_x += self.ball_dx
        self.ball_y += self.ball_dy
        
        # Top/bottom wall collision
        if self.ball_y <= 0 or self.ball_y >= self.HEIGHT - self.BALL_SIZE:
            self.ball_dy = -self.ball_dy
            self.ball_y = max(0, min(self.HEIGHT - self.BALL_SIZE, self.ball_y))
        
        # Player paddle collision (left side)
        paddle_left = 30
        paddle_right = 30 + self.PADDLE_WIDTH
        if (self.ball_x <= paddle_right and 
            self.ball_x + self.BALL_SIZE >= paddle_left and
            self.player_y <= self.ball_y + self.BALL_SIZE and
            self.ball_y <= self.player_y + self.PADDLE_HEIGHT):
            
            self.ball_x = paddle_right  # Prevent sticking
            self.ball_dx = abs(self.ball_dx)  # Bounce right
            
            # Calculate hit position (0 = top, 1 = bottom)
            ball_center = self.ball_y + self.BALL_SIZE / 2
            paddle_center = self.player_y + self.PADDLE_HEIGHT / 2
            hit_offset = (ball_center - paddle_center) / (self.PADDLE_HEIGHT / 2)
            
            # Angle based on hit position (-1 to 1 range)
            # Hitting edges gives steeper angles
            self.ball_dy = hit_offset * self.BALL_SPEED * 1.2
            
            # Slight speed increase on each hit (max 1.5x original)
            speed = (self.ball_dx**2 + self.ball_dy**2) ** 0.5
            if speed < self.BALL_SPEED * 1.5:
                self.ball_dx *= 1.05
        
        # AI paddle collision (right side)
        ai_x = self.WIDTH - 30 - self.PADDLE_WIDTH
        if (self.ball_x + self.BALL_SIZE >= ai_x and 
            self.ball_x <= ai_x + self.PADDLE_WIDTH and
            self.ai_y <= self.ball_y + self.BALL_SIZE and
            self.ball_y <= self.ai_y + self.PADDLE_HEIGHT):
            
            self.ball_x = ai_x - self.BALL_SIZE  # Prevent sticking
            self.ball_dx = -abs(self.ball_dx)  # Bounce left
            
            # Calculate hit position for AI paddle too
            ball_center = self.ball_y + self.BALL_SIZE / 2
            paddle_center = self.ai_y + self.PADDLE_HEIGHT / 2
            hit_offset = (ball_center - paddle_center) / (self.PADDLE_HEIGHT / 2)
            self.ball_dy = hit_offset * self.BALL_SPEED * 1.0
        
        # Scoring
        if self.ball_x <= 0:
            # AI scores - player missed
            self.ai_score += 1
            self._reset_ball(direction=1)
            
            # Check AI win condition
            if self.ai_score >= self.AI_WIN_SCORE:
                self._trigger_loss()
        elif self.ball_x >= self.WIDTH:
            # Player scores - ball passed right boundary
            self.player_score += 1
            self._reset_ball(direction=-1)
            
            # Check win condition
            if self.player_score >= self.WIN_SCORE:
                self._trigger_win()
    
    def _reset_ball(self, direction: int):
        """Reset ball to center with randomized Y position after score."""
        self.ball_x = self.WIDTH // 2
        # Randomize Y position within playable area (with padding from edges)
        padding = self.BALL_SIZE * 3
        self.ball_y = random.randint(padding, self.HEIGHT - padding)
        self.ball_dx = self.BALL_SPEED * direction
        # Randomize vertical direction
        self.ball_dy = (self.BALL_SPEED // 2) * random.choice([-1, 1])
    
    def _trigger_win(self):
        """
        Trigger win state - freeze gameplay and prepare flag reveal.
        This is THE ONLY path to flag reconstruction.
        """
        self.game_won = True
        self.game_active = False
    
    def _trigger_loss(self):
        """Trigger loss state - AI won."""
        self.game_lost = True
        self.game_active = False
    
    def get_verified_win_state(self) -> bool:
        """
        Returns True ONLY if win condition was legitimately achieved.
        This is the gate for flag reconstruction.
        """
        return self.game_won and self.player_score >= self.WIN_SCORE
    
    def render(self):
        """Render game state to screen."""
        self.screen.fill((0, 0, 0))  # Black background
        
        if self.game_won:
            self._render_win_screen()
        elif self.game_lost:
            self._render_lose_screen()
        else:
            self._render_game()
        
        pygame.display.flip()
    
    def _render_game(self):
        """Render active gameplay."""
        # Choose paddle color based on hand detection
        paddle_color = self.COLOR_HAND_DETECTED if self.hand_detected else self.COLOR_NO_HAND
        
        # Player paddle (colored based on hand detection)
        pygame.draw.rect(self.screen, paddle_color,
                        (30, self.player_y, self.PADDLE_WIDTH, self.PADDLE_HEIGHT))
        
        # Draw movement arrow near paddle
        self._draw_direction_arrow()
        
        # AI paddle (white, right side)
        pygame.draw.rect(self.screen, (255, 255, 255),
                        (self.WIDTH - 30 - self.PADDLE_WIDTH, self.ai_y, 
                         self.PADDLE_WIDTH, self.PADDLE_HEIGHT))
        
        # Ball (white)
        pygame.draw.rect(self.screen, (255, 255, 255),
                        (self.ball_x, self.ball_y, self.BALL_SIZE, self.BALL_SIZE))
        
        # Center line
        for y in range(0, self.HEIGHT, 30):
            pygame.draw.rect(self.screen, (100, 100, 100),
                           (self.WIDTH // 2 - 2, y, 4, 15))
        
        # Scores (minimal text)
        player_text = self.font.render(str(self.player_score), True, (255, 255, 255))
        ai_text = self.font.render(str(self.ai_score), True, (255, 255, 255))
        
        self.screen.blit(player_text, (self.WIDTH // 4, 20))
        self.screen.blit(ai_text, (3 * self.WIDTH // 4 - 30, 20))
        
    
    def _draw_direction_arrow(self):
        """Draw arrows at top and bottom of board indicating movement direction."""
        if not self.hand_detected:
            return
        
        arrow_x = 60  # Left side of screen
        
        if self.movement_direction == -1:  # Moving up - arrow at top
            # Up arrow at top
            points = [
                (arrow_x, 25),
                (arrow_x - 12, 45),
                (arrow_x + 12, 45)
            ]
            pygame.draw.polygon(self.screen, self.COLOR_ARROW, points)
        elif self.movement_direction == 1:  # Moving down - arrow at bottom
            # Down arrow at bottom
            points = [
                (arrow_x, self.HEIGHT - 25),
                (arrow_x - 12, self.HEIGHT - 45),
                (arrow_x + 12, self.HEIGHT - 45)
            ]
            pygame.draw.polygon(self.screen, self.COLOR_ARROW, points)
    
    def _render_win_screen(self):
        """Render victory screen with flag."""
        # Victory text
        win_text = self.font.render("YOU WIN!", True, (255, 255, 255))
        win_rect = win_text.get_rect(center=(self.WIDTH // 2, self.HEIGHT // 3))
        self.screen.blit(win_text, win_rect)
        
        # Reconstruct and display flag (ONLY if legitimately won)
        flag = reconstruct_flag(self.get_verified_win_state())
        flag_text = self.small_font.render(f"FLAG: {flag}", True, (0, 255, 0))
        flag_rect = flag_text.get_rect(center=(self.WIDTH // 2, self.HEIGHT // 2))
        self.screen.blit(flag_text, flag_rect)
        
        # Exit instruction
        exit_text = self.small_font.render("Press ESC or close window to exit", True, (150, 150, 150))
        exit_rect = exit_text.get_rect(center=(self.WIDTH // 2, 2 * self.HEIGHT // 3))
        self.screen.blit(exit_text, exit_rect)
    
    def _render_lose_screen(self):
        """Render game over screen when AI wins."""
        # Game Over text
        lose_text = self.font.render("GAME OVER!", True, (255, 0, 0))
        lose_rect = lose_text.get_rect(center=(self.WIDTH // 2, self.HEIGHT // 3))
        self.screen.blit(lose_text, lose_rect)
        
        # AI wins message
        ai_text = self.small_font.render("Better luck next time.", True, (255, 100, 100))
        ai_rect = ai_text.get_rect(center=(self.WIDTH // 2, self.HEIGHT // 2))
        self.screen.blit(ai_text, ai_rect)
        
        # Exit instruction
        exit_text = self.small_font.render("Press ESC or close window to exit", True, (150, 150, 150))
        exit_rect = exit_text.get_rect(center=(self.WIDTH // 2, 2 * self.HEIGHT // 3))
        self.screen.blit(exit_text, exit_rect)
