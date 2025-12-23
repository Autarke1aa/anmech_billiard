from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional

import numpy as np
import pygame

from constants import (
    AIM_LINE_COLOR,
    BACKGROUND_COLOR,
    DIAMOND_COLOR,
    FELT_COLOR,
    FELT_HILIGHT,
    POCKET_COLOR,
    RAIL_COLOR,
    RAIL_HILIGHT,
    SPIN_WIDGET_DOT_RADIUS,
    SPIN_WIDGET_MAX_OFFSET_FRAC,
    UI_BG_COLOR,
    UI_TEXT_COLOR,
    WINDOW_SIZE,
)
from entities import Ball, Pocket, Table


# ----------------------------------------------------------------------
# Table rendering
# ----------------------------------------------------------------------


def draw_table(screen: pygame.Surface, table: Table, pockets: List[Pocket]) -> None:
    """Draw a standard looking pool table procedurally (no themes)."""
    screen.fill(BACKGROUND_COLOR)

    # Outer rail (wood)
    rail_pad = 46
    outer = pygame.Rect(
        table.left - rail_pad,
        table.top - rail_pad,
        table.width + 2 * rail_pad,
        table.height + 2 * rail_pad,
    )
    pygame.draw.rect(screen, RAIL_COLOR, outer, border_radius=26)

    # Rail highlight
    hilight = outer.inflate(-12, -12)
    pygame.draw.rect(screen, RAIL_HILIGHT, hilight, width=6, border_radius=22)

    # Felt
    inner = pygame.Rect(table.left, table.top, table.width, table.height)
    pygame.draw.rect(screen, FELT_COLOR, inner, border_radius=10)

    # Subtle center highlight band
    band = pygame.Rect(inner.left + 10, inner.centery - 40, inner.width - 20, 80)
    pygame.draw.rect(screen, FELT_HILIGHT, band, border_radius=18)

    # Diamonds on rails
    _draw_diamonds(screen, outer, inner)

    # Pockets
    for p in pockets:
        pygame.draw.circle(screen, POCKET_COLOR, (int(p.x), int(p.y)), int(p.radius))


def _draw_diamonds(screen: pygame.Surface, outer: pygame.Rect, inner: pygame.Rect) -> None:
    # Simple diamonds: 3 on each long rail, 2 on each short rail
    def diamond(center: Tuple[int, int]) -> None:
        x, y = center
        pts = [(x, y - 6), (x + 10, y), (x, y + 6), (x - 10, y)]
        pygame.draw.polygon(screen, DIAMOND_COLOR, pts)

    # long rails
    xs = [inner.left + inner.width // 4, inner.centerx, inner.left + 3 * inner.width // 4]
    y_top = outer.top + 16
    y_bot = outer.bottom - 16
    for x in xs:
        diamond((x, y_top))
        diamond((x, y_bot))

    # short rails
    ys = [inner.top + inner.height // 3, inner.top + 2 * inner.height // 3]
    x_left = outer.left + 16
    x_right = outer.right - 16
    for y in ys:
        diamond((x_left, y))
        diamond((x_right, y))


# ----------------------------------------------------------------------
# Spin selector (right margin)
# ----------------------------------------------------------------------


@dataclass
class SpinWidget:
    center: Tuple[int, int]
    radius: int
    offset: Tuple[float, float] = (0.0, 0.0)  # normalized in [-1,1]
    dragging: bool = False

    @property
    def max_offset_px(self) -> float:
        return self.radius * SPIN_WIDGET_MAX_OFFSET_FRAC

    def reset(self) -> None:
        self.offset = (0.0, 0.0)

    def hit_test(self, pos: Tuple[int, int]) -> bool:
        x, y = pos
        cx, cy = self.center
        return (x - cx) ** 2 + (y - cy) ** 2 <= self.radius ** 2

    def set_from_mouse(self, pos: Tuple[int, int]) -> None:
        mx, my = pos
        cx, cy = self.center
        dx = mx - cx
        dy = my - cy
        r = math.hypot(dx, dy)
        max_r = self.max_offset_px
        if r > max_r and r > 0:
            dx *= max_r / r
            dy *= max_r / r
        # normalized [-1,1]
        self.offset = (dx / max_r if max_r else 0.0, dy / max_r if max_r else 0.0)


def draw_spin_widget(screen: pygame.Surface, widget: SpinWidget, font: pygame.font.Font) -> None:
    cx, cy = widget.center

    # Panel background
    panel = pygame.Rect(cx - widget.radius - 30, cy - widget.radius - 56, 2 * widget.radius + 60, 2 * widget.radius + 110)
    pygame.draw.rect(screen, (0, 0, 0), panel, border_radius=14)
    pygame.draw.rect(screen, UI_TEXT_COLOR, panel, width=2, border_radius=14)

    label = font.render("SPIN", True, UI_TEXT_COLOR)
    screen.blit(label, label.get_rect(midtop=(cx, panel.top + 10)))

    # Outer circle
    pygame.draw.circle(screen, (235, 235, 235), (cx, cy), widget.radius, width=2)

    # Crosshairs
    pygame.draw.line(screen, (235, 235, 235), (cx - widget.radius + 10, cy), (cx + widget.radius - 10, cy), width=1)
    pygame.draw.line(screen, (235, 235, 235), (cx, cy - widget.radius + 10), (cx, cy + widget.radius - 10), width=1)

    # Inner guide circle
    pygame.draw.circle(screen, (235, 235, 235), (cx, cy), int(widget.max_offset_px), width=1)

    # Dot
    ox, oy = widget.offset
    dx = int(ox * widget.max_offset_px)
    dy = int(oy * widget.max_offset_px)
    pygame.draw.circle(screen, (235, 90, 90), (cx + dx, cy + dy), SPIN_WIDGET_DOT_RADIUS)

    # Hint
    hint = font.render("Drag the dot", True, (210, 210, 210))
    screen.blit(hint, hint.get_rect(midtop=(cx, cy + widget.radius + 12)))


# ----------------------------------------------------------------------
# Ball sphere renderer (numbers roll out of view)
# ----------------------------------------------------------------------


class BallSphereRenderer:
    """CPU renderer for shaded spheres with a full surface texture.

    Uses an equirectangular 2:1 texture (H x W). The mapping is chosen so that
    the front direction (towards the camera, +Z in screen/world coordinates)
    lies at texture center (u=W/2, v=H/2).
    """

    def __init__(self, radius: int, supersample: int = 2) -> None:
        self.radius = int(radius)
        self.supersample = max(1, int(supersample))
        self.r_hi = self.radius * self.supersample
        self.size_hi = 2 * self.r_hi

        # Precompute screen-space normals for the front hemisphere.
        # Screen/world coordinates: x right, y down, z out of screen.
        grid = (np.arange(self.size_hi, dtype=np.float32) + 0.5) - self.r_hi
        xx, yy = np.meshgrid(grid, grid)
        x = xx / self.r_hi
        y = yy / self.r_hi
        rr2 = x * x + y * y
        mask = rr2 <= 1.0
        z = np.zeros_like(x)
        z[mask] = np.sqrt(1.0 - rr2[mask])

        self.mask = mask
        self.nx = x
        self.ny = y
        self.nz = z

        # Lighting in screen coords
        light = np.array([-0.45, -0.55, 0.70], dtype=np.float32)
        light /= np.linalg.norm(light)
        self.light = light

        # Precompute diffuse term per pixel (depends only on n_screen)
        ndotl = (x * light[0] + y * light[1] + z * light[2])
        ndotl = np.clip(ndotl, 0.0, 1.0)
        self.diffuse = 0.25 + 0.85 * ndotl

        # Specular (simple Blinn-Phong)
        view = np.array([0.0, 0.0, 1.0], dtype=np.float32)
        h = light + view
        h /= np.linalg.norm(h)
        ndoth = np.clip(x * h[0] + y * h[1] + z * h[2], 0.0, 1.0)
        self.spec = (ndoth ** 38) * 0.55

        # Alpha mask
        self.alpha = np.zeros((self.size_hi, self.size_hi), dtype=np.uint8)
        self.alpha[mask] = 255

    @staticmethod
    def _rot_matrix_from_quat_conj(qw: float, qx: float, qy: float, qz: float) -> np.ndarray:
        """Rotation matrix for world->body using q_conj.

        Ball stores q as body->world. Inverse is conjugate.
        """
        # conj(q) = (qw, -qx, -qy, -qz)
        x = -qx
        y = -qy
        z = -qz
        w = qw

        xx = x * x
        yy = y * y
        zz = z * z
        xy = x * y
        xz = x * z
        yz = y * z
        wx = w * x
        wy = w * y
        wz = w * z

        # Row-major 3x3
        return np.array(
            [
                [1.0 - 2.0 * (yy + zz), 2.0 * (xy - wz), 2.0 * (xz + wy)],
                [2.0 * (xy + wz), 1.0 - 2.0 * (xx + zz), 2.0 * (yz - wx)],
                [2.0 * (xz - wy), 2.0 * (yz + wx), 1.0 - 2.0 * (xx + yy)],
            ],
            dtype=np.float32,
        )

    def render(self, ball: Ball, tex: np.ndarray) -> pygame.Surface:
        """Render a shaded sphere surface for a given ball orientation.

        Parameters
        ----------
        ball : Ball
            Must contain quaternion q (body->world).
        tex : np.ndarray
            Equirectangular texture, uint8 array of shape (H, W, 3).
        """
        H, W, _ = tex.shape

        # Rotate screen hemisphere normals into body frame
        R = self._rot_matrix_from_quat_conj(ball.q_w, ball.q_x, ball.q_y, ball.q_z)

        bx = R[0, 0] * self.nx + R[0, 1] * self.ny + R[0, 2] * self.nz
        by = R[1, 0] * self.nx + R[1, 1] * self.ny + R[1, 2] * self.nz
        bz = R[2, 0] * self.nx + R[2, 1] * self.ny + R[2, 2] * self.nz

        # Equirect mapping with front at center:
        # lon around vertical axis (y), measured in x-z plane
        # lat from -y (because screen y grows down)
        lon = np.arctan2(bx, bz)  # [-pi, pi]
        lat = np.arcsin(np.clip(-by, -1.0, 1.0))  # [-pi/2, pi/2]

        u = (lon / (2.0 * math.pi) + 0.5) * W
        v = (lat / math.pi + 0.5) * H

        ui = (u.astype(np.int32) % W)
        vi = np.clip(v.astype(np.int32), 0, H - 1)

        # Sample albedo
        albedo = tex[vi, ui]  # (size,size,3)

        # Apply shading in screen space
        shaded = (albedo.astype(np.float32) * self.diffuse[..., None])
        shaded += self.spec[..., None] * 255.0
        shaded = np.clip(shaded, 0.0, 255.0).astype(np.uint8)

        # Compose into RGBA
        surf = pygame.Surface((self.size_hi, self.size_hi), pygame.SRCALPHA)
        pygame.surfarray.pixels3d(surf)[:, :, :] = np.transpose(shaded, (1, 0, 2))
        pygame.surfarray.pixels_alpha(surf)[:, :] = np.transpose(self.alpha, (1, 0))

        if self.supersample > 1:
            surf = pygame.transform.smoothscale(surf, (2 * self.radius, 2 * self.radius))

        return surf


def draw_ball_sphere(
    screen: pygame.Surface,
    ball: Ball,
    texture: np.ndarray,
    renderer: BallSphereRenderer,
) -> None:
    """Draw a textured, shaded ball with a soft shadow."""
    R = ball.radius

    # Soft shadow
    shadow = pygame.Surface((2 * R + 10, R + 12), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 85), shadow.get_rect())
    screen.blit(shadow, (int(ball.x - (R + 5)), int(ball.y + R * 0.55)))

    img = renderer.render(ball, texture)
    rect = img.get_rect(center=(int(ball.x), int(ball.y)))
    screen.blit(img, rect)


# ----------------------------------------------------------------------
# HUD / helper UI (kept from your original)
# ----------------------------------------------------------------------


def draw_potted_message(screen: pygame.Surface, font: pygame.font.Font, text: str) -> None:
    surf = font.render(text, True, UI_TEXT_COLOR)
    rect = surf.get_rect(midtop=(WINDOW_SIZE[0] // 2, 10))
    bg_rect = rect.inflate(20, 10)
    pygame.draw.rect(screen, UI_BG_COLOR, bg_rect, border_radius=8)
    screen.blit(surf, rect)


def draw_power_indicator(
    screen: pygame.Surface,
    font: pygame.font.Font,
    current_power: float,
    min_power: float,
    max_power: float,
) -> None:
    bar_width = 260
    bar_height = 18
    bar_x = (WINDOW_SIZE[0] - bar_width) // 2
    bar_y = WINDOW_SIZE[1] - 42

    fill_ratio = (current_power - min_power) / max(1e-9, (max_power - min_power))
    fill_ratio = max(0.0, min(1.0, fill_ratio))
    fill_width = int(bar_width * fill_ratio)

    pygame.draw.rect(screen, (35, 35, 35), pygame.Rect(bar_x, bar_y, bar_width, bar_height), border_radius=8)
    pygame.draw.rect(screen, (220, 190, 70), pygame.Rect(bar_x, bar_y, fill_width, bar_height), border_radius=8)
    pygame.draw.rect(screen, UI_TEXT_COLOR, pygame.Rect(bar_x, bar_y, bar_width, bar_height), width=2, border_radius=8)

    power_text = f"Power: {int(current_power // 100)}"
    text_surf = font.render(power_text, True, UI_TEXT_COLOR)
    text_rect = text_surf.get_rect(center=(WINDOW_SIZE[0] // 2, bar_y - 14))
    screen.blit(text_surf, text_rect)


def draw_cue_stick(
    screen: pygame.Surface,
    cue_ball: Ball,
    angle: float,
    power: float,
    max_power: float,
) -> None:
    """Draw a simple cue stick (procedural) behind the cue ball."""
    # How far the cue pulls back
    pull = 55 + (power / max_power) * 120

    ux = math.cos(angle)
    uy = math.sin(angle)

    tip_x = cue_ball.x - ux * (cue_ball.radius + 2)
    tip_y = cue_ball.y - uy * (cue_ball.radius + 2)

    back_x = cue_ball.x - ux * (cue_ball.radius + pull)
    back_y = cue_ball.y - uy * (cue_ball.radius + pull)

    # Cue shaft
    pygame.draw.line(screen, (200, 170, 120), (int(back_x), int(back_y)), (int(tip_x), int(tip_y)), width=6)
    # Dark handle segment
    handle_x = cue_ball.x - ux * (cue_ball.radius + pull * 0.85)
    handle_y = cue_ball.y - uy * (cue_ball.radius + pull * 0.85)
    pygame.draw.line(screen, (90, 60, 35), (int(back_x), int(back_y)), (int(handle_x), int(handle_y)), width=8)
    # Tip
    pygame.draw.circle(screen, (235, 235, 235), (int(tip_x), int(tip_y)), 4)

    # Aim line (short)
    line_len = 120
    ax1 = cue_ball.x + ux * (cue_ball.radius + 4)
    ay1 = cue_ball.y + uy * (cue_ball.radius + 4)
    ax2 = cue_ball.x + ux * (cue_ball.radius + line_len)
    ay2 = cue_ball.y + uy * (cue_ball.radius + line_len)
    pygame.draw.line(screen, AIM_LINE_COLOR, (int(ax1), int(ay1)), (int(ax2), int(ay2)), width=2)


def draw_info_button(screen: pygame.Surface, font: pygame.font.Font, rect: pygame.Rect, is_open: bool) -> None:
    label = "INFO" if not is_open else "CLOSE"
    pygame.draw.rect(screen, UI_BG_COLOR, rect, border_radius=8)
    pygame.draw.rect(screen, UI_TEXT_COLOR, rect, width=2, border_radius=8)

    text_surf = font.render(label, True, UI_TEXT_COLOR)
    text_rect = text_surf.get_rect(center=rect.center)
    screen.blit(text_surf, text_rect)


def draw_info_panel(screen: pygame.Surface, font: pygame.font.Font) -> None:
    lines = [
        "Controls:",
        "• Mouse: aim",
        "• Wheel: power",
        "• Left click: shoot",
        "• Spin: drag selector",
    ]
    padding = 10
    line_surfs = [font.render(line, True, UI_TEXT_COLOR) for line in lines]
    max_width = max(s.get_width() for s in line_surfs)
    total_height = sum(s.get_height() for s in line_surfs) + 4 * (len(lines) - 1)

    panel_width = max_width + 2 * padding
    panel_height = total_height + 2 * padding

    panel_x = 20
    panel_y = WINDOW_SIZE[1] - 60 - panel_height - 10
    panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)

    pygame.draw.rect(screen, UI_BG_COLOR, panel_rect, border_radius=10)
    pygame.draw.rect(screen, UI_TEXT_COLOR, panel_rect, width=2, border_radius=10)

    y = panel_rect.top + padding
    for surf in line_surfs:
        rect = surf.get_rect(left=panel_rect.left + padding, top=y)
        screen.blit(surf, rect)
        y += surf.get_height() + 4


def draw_achievement(
    screen: pygame.Surface,
    font: pygame.font.Font,
    player: int,
    achievement_name: str,
    achievement_desc: str,
    progress: float,
) -> None:
    # Kept very close to your original; only minor style tweaks.
    width = 420
    height = 82
    x = (WINDOW_SIZE[0] - width) // 2
    start_y = 100
    y = int(-height + progress * (height + start_y))

    bg_color = (30, 30, 40, 230)
    border_color = (255, 215, 0, 255)
    title_color = (255, 215, 0, 255)
    text_color = (255, 255, 255, 255)
    player_color = (100, 200, 255, 255)

    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(surf, bg_color, (0, 0, width, height), border_radius=12)
    pygame.draw.rect(surf, border_color, (0, 0, width, height), width=3, border_radius=12)

    title_font = pygame.font.SysFont(None, 32, bold=True)
    desc_font = pygame.font.SysFont(None, 24)
    player_font = pygame.font.SysFont(None, 28, bold=True)

    title_surf = title_font.render("Достижение разблокировано!", True, title_color)
    surf.blit(title_surf, title_surf.get_rect(center=(width // 2, 20)))

    name_surf = player_font.render(achievement_name, True, player_color)
    surf.blit(name_surf, name_surf.get_rect(center=(width // 2, 46)))

    desc_surf = desc_font.render(achievement_desc, True, text_color)
    surf.blit(desc_surf, desc_surf.get_rect(center=(width // 2, 66)))

    screen.blit(surf, (x, y))
