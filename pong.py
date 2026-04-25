#!/usr/bin/env python3
"""
Terminal Pong Game
Controls:
  Player 1 (Left): W = Up, S = Down
  Player 2 (Right): Arrow Keys = Up/Down
  Q = Quit
"""

import curses
import time
import random


def draw_ascii_art(stdscr):
    """Draw ASCII art banner at top of screen."""
    art = [
        r"  _   _                 _                 _____     _     _            ",
        r" | \ | |   /\   ____| |_ _ __ __ _    |_   _|__ | |__ | | __ _ _ __ ",
        r" |  \| |  /  \ \ __| __| '__/ _` |    | |/ _ \| '_ \| |/ _` | '__|",
        r" | |\  | / /\ \__\ | |_| | | (_| |    | | (_) | | | | | (_| | |",
        r" |_| \_|/_/    \___|__|_|  \__,_|    |_|\___/|_| |_|_|\__,_|_|",
    ]
    sh, sw = stdscr.getmaxyx()
    start_row = 2
    for i, line in enumerate(art):
        if start_row + i < sh - 1:
            try:
                stdscr.addstr(start_row + i, max(0, sw // 2 - len(line) // 2), line)
            except curses.error:
                pass


def main(stdscr):
    # Initialize curses
    curses.curs_set(0)  # Hide cursor
    stdscr.nodelay(1)   # Non-blocking input
    stdscr.timeout(50)   # Refresh rate in ms

    # Get screen dimensions
    sh, sw = stdscr.getmaxyx()

    # Show start screen with ASCII art
    stdscr.clear()
    draw_ascii_art(stdscr)
    try:
        stdscr.addstr(sh // 2 + 8, sw // 2 - 15, "Press SPACE to Start")
        stdscr.addstr(sh // 2 + 10, sw // 2 - 20, "W/S: Player 1  |  UP/DN: Player 2  |  Q: Quit")
    except curses.error:
        pass
    stdscr.refresh()
    # Wait for SPACE to start
    while True:
        key = stdscr.getch()
        if key == ord(' '):
            break
        elif key == ord('q'):
            return

    # Create windows for paddles and ball
    # Player 1 paddle (left side)
    p1_y = sh // 2 - 5
    p1_score = 0

    # Player 2 paddle (right side)
    p2_y = sh // 2 - 5
    p2_score = 0

    # Ball
    ball_x = sw // 2
    ball_y = sh // 2
    ball_dx = 1
    ball_dy = 1

    # Paddle dimensions
    paddle_height = 9
    paddle_width = 1

    # Game over flag
    game_over = False
    win_score = 11

    # Main game loop
    while not game_over:
        # Clear screen
        stdscr.clear()

        # Draw center line
        for i in range(1, sh - 1):
            try:
                stdscr.addch(i, sw // 2, curses.ACS_VLINE)
            except curses.error:
                pass

        # Draw top and bottom walls
        # Avoid last cell of last row — curses raises ERR when cursor wraps off-screen
        for i in range(sw - 1):
            try:
                stdscr.addch(0, i, curses.ACS_HLINE)
                stdscr.addch(sh - 1, i, curses.ACS_HLINE)
            except curses.error:
                pass

        # Draw paddles
        for i in range(paddle_height):
            if 0 <= p1_y + i < sh - 1:
                try:
                    stdscr.addstr(p1_y + i, 2, '|')
                except curses.error:
                    pass
            if 0 <= p2_y + i < sh - 1:
                try:
                    stdscr.addstr(p2_y + i, sw - 3, '|')
                except curses.error:
                    pass

        # Draw ball
        if 0 < ball_y < sh - 1 and 0 < ball_x < sw - 2:
            try:
                stdscr.addstr(int(ball_y), int(ball_x), 'O')
            except curses.error:
                pass

        # Draw scores — row 1 to avoid overwriting top wall
        score_str = f" {p1_score} : {p2_score} "
        try:
            stdscr.addstr(1, sw // 2 - len(score_str) // 2, score_str)
        except curses.error:
            pass

        # Draw controls hint — row sh-2 to avoid last-cell ERR
        controls = "W/S: P1  |  UP/DN: P2  |  Q: Quit"
        try:
            stdscr.addstr(sh - 2, sw // 2 - len(controls) // 2, controls)
        except curses.error:
            pass

        # Refresh screen
        stdscr.refresh()


        # Move paddles based on input
        key = stdscr.getch()

        if key == ord('w') and p1_y > 1:
            p1_y -= 2
        elif key == ord('s') and p1_y + paddle_height < sh - 1:
            p1_y += 2
        elif key == curses.KEY_UP and p2_y > 1:
            p2_y -= 2
        elif key == curses.KEY_DOWN and p2_y + paddle_height < sh - 1:
            p2_y += 2
        elif key == ord('q'):
            game_over = True
            continue

        # Move ball
        ball_x += ball_dx
        ball_y += ball_dy

        # Ball collision with top/bottom walls
        if ball_y <= 1 or ball_y >= sh - 2:
            ball_dy *= -1

        # Ball collision with paddles
        # Player 1 paddle (left)
        if ball_x <= 3 and p1_y <= ball_y <= p1_y + paddle_height - 1:
            ball_dx = abs(ball_dx)  # Bounce right
            # Add slight angle variation based on where ball hits paddle
            offset = (ball_y - (p1_y + paddle_height // 2)) / (paddle_height // 2)
            ball_dy = int(offset * 2)

        # Player 2 paddle (right)
        if ball_x >= sw - 4 and p2_y <= ball_y <= p2_y + paddle_height - 1:
            ball_dx = -abs(ball_dx)  # Bounce left
            offset = (ball_y - (p2_y + paddle_height // 2)) / (paddle_height // 2)
            ball_dy = int(offset * 2)

        # Ensure ball_dx is never 0
        if ball_dx == 0:
            ball_dx = 1 if random.random() > 0.5 else -1

        # Ball out of bounds - score
        if ball_x < 1:
            p2_score += 1
            ball_x = sw // 2
            ball_y = sh // 2
            ball_dx = -1
            ball_dy = random.choice([-1, 1])
            time.sleep(1)
        elif ball_x > sw - 1:
            p1_score += 1
            ball_x = sw // 2
            ball_y = sh // 2
            ball_dx = 1
            ball_dy = random.choice([-1, 1])
            time.sleep(1)

        # Check for winner
        if p1_score >= win_score or p2_score >= win_score:
            game_over = True

    # Game over screen
    stdscr.clear()
    draw_ascii_art(stdscr)
    winner = "Player 1" if p1_score >= win_score else "Player 2"
    msg = f"Game Over! {winner} wins! Score: {p1_score} - {p2_score}"
    try:
        stdscr.addstr(sh // 2 + 8, sw // 2 - len(msg) // 2, msg)
        stdscr.addstr(sh // 2 + 10, sw // 2 - 10, "Press any key to exit...")
    except curses.error:
        pass
    stdscr.refresh()
    stdscr.getch()

if __name__ == "__main__":
    curses.wrapper(main)
