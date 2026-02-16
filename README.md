# Pong CTF - Code Documentation

Webcam-controlled Pong game for CTF challenges. Control the paddle with hand gestures to win and reveal the flag.

---

## Architecture

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Camera     │ →  │    Intent    │ →  │    Engine    │ ←  │     Flag     │
│   Layer      │    │  Translation │    │   (Game)     │    │ Obfuscation  │
└──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
    camera.py          intent.py           engine.py           flag.py
```

---

## File Descriptions

| File | Purpose | Lines |
|------|---------|-------|
| `main.py` | Entry point, game loop | 80 |
| `camera.py` | Hand tracking via MediaPipe | 126 |
| `intent.py` | Translates hand signals to paddle intents | 36 |
| `engine.py` | Core game logic (Pong) | 320 |
| `flag.py` | XOR-based flag obfuscation | 72 |

---

## main.py

Entry point that orchestrates all components.

| Function | Description |
|----------|-------------|
| `main()` | Game loop: captures hand signals, translates to intents, updates game, renders |

---

## camera.py

Handles webcam input and MediaPipe hand tracking.

| Item | Type | Description |
|------|------|-------------|
| `ensure_model()` | Function | Downloads hand landmarker model if missing |
| `HandSignal` | Dataclass | Normalized signal: `y_normalized` (0-1), `detected`, `direction` (-1/0/1) |
| `CameraProcessor` | Class | Main camera handler |
| `CameraProcessor.__init__()` | Method | Initializes camera, MediaPipe, smoothing buffer |
| `CameraProcessor.process_frame()` | Method | Captures frame, detects hand, returns `HandSignal` |
| `CameraProcessor.release()` | Method | Cleans up camera resources |

---

## intent.py

Translates camera signals to game-understandable intents.

| Item | Type | Description |
|------|------|-------------|
| `PaddleIntent` | Dataclass | Movement intent: `target_y_ratio` (0-1), `should_move` |
| `translate_signal()` | Function | Converts `HandSignal` → `PaddleIntent` |

---

## engine.py

Core Pong game logic - the only component that modifies game state.

| Item | Type | Description |
|------|------|-------------|
| `GameEngine` | Class | Main game controller |
| `__init__()` | Method | Initializes pygame, fonts, calls `reset_game()` |
| `reset_game()` | Method | Resets paddles, ball, scores to initial state |
| `set_hand_feedback()` | Method | Updates visual feedback for hand detection |
| `apply_paddle_intent()` | Method | Moves player paddle based on intent |
| `update_ai()` | Method | AI paddle tracking logic |
| `update_ball()` | Method | Ball physics, collisions, scoring |
| `_reset_ball()` | Method | Resets ball to center after score |
| `_trigger_win()` | Method | Sets win state, only path to flag |
| `_trigger_loss()` | Method | Sets loss state (AI won) |
| `get_verified_win_state()` | Method | Returns True only if legitimately won |
| `render()` | Method | Main render dispatcher |
| `_render_game()` | Method | Draws paddles, ball, scores |
| `_draw_direction_arrow()` | Method | Shows movement direction arrows |
| `_render_win_screen()` | Method | Victory screen with flag |
| `_render_lose_screen()` | Method | Game over screen |

---

## flag.py

XOR-based flag obfuscation for CTF challenge.

| Item | Type | Description |
|------|------|-------------|
| `_FLAG_PARTS` | Constant | XOR-encrypted flag bytes split into 5 parts |
| `_XOR_KEY` | Constant | XOR key (0x59) for decryption |
| `xor_decode()` | Function | In-place XOR decode: `data[i] ^= key` |
| `reconstruct_flag()` | Function | Decodes and returns flag (only if verified win) |
| `encode_flag()` | Function | Utility to encode new flags for storage |

---

## Control Flow

1. `main.py` → `camera.process_frame()` → **HandSignal**
2. **HandSignal** → `translator.translate()` → **PaddleIntent**  
3. **PaddleIntent** → `engine.apply_paddle_intent()` → Paddle moves
4. `engine.update_ball()` → Checks win condition
5. If won → `reconstruct_flag()` → Decodes and displays flag
