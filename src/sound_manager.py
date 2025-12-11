import pygame
from typing import Dict, Optional
from constants import (
    SOUND_CUE_HIT_PATH,
    SOUND_RAIL_HIT_PATH,
    SOUND_POCKET_PATH,
    SOUND_BALL_HIT_PATH,
    SOUND_VOLUME_MASTER,
    SOUND_VOLUME_CUE,
    SOUND_VOLUME_RAIL,
    SOUND_VOLUME_POCKET,
    SOUND_VOLUME_BALL,
    SOUND_ACHIEVEMENT_PATH,
    SOUND_VOLUME_ACHIEVEMENT,
)


class SoundManager:
    """Менеджер звуков для игры в бильярд."""
    
    def __init__(self):
        """Инициализация менеджера звуков."""
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.master_volume = SOUND_VOLUME_MASTER
        self.is_muted = False
        
        # Резервируем каналы для каждого типа звука
        # Каналы позволяют мгновенное воспроизведение без задержки
        self.channel_cue = pygame.mixer.Channel(0)
        self.channel_rail = pygame.mixer.Channel(1)
        self.channel_pocket = pygame.mixer.Channel(2)
        self.channel_ball = pygame.mixer.Channel(3)
        self.channel_achievement = pygame.mixer.Channel(4)
        
        # Устанавливаем приоритеты
        pygame.mixer.set_reserved(5) 
        
        self.load_sounds()
    
    def load_sounds(self) -> None:
        """Загрузка всех звуковых файлов."""
        try:
            # Загружаем звуки
            self.sounds["cue_hit"] = pygame.mixer.Sound(SOUND_CUE_HIT_PATH)
            self.sounds["rail_hit"] = pygame.mixer.Sound(SOUND_RAIL_HIT_PATH)
            self.sounds["pocket"] = pygame.mixer.Sound(SOUND_POCKET_PATH)
            self.sounds["ball_hit"] = pygame.mixer.Sound(SOUND_BALL_HIT_PATH)
            self.sounds["achievement"] = pygame.mixer.Sound(SOUND_ACHIEVEMENT_PATH)
            
            # Настройка громкости для каждого звука
            self.sounds["cue_hit"].set_volume(SOUND_VOLUME_CUE * self.master_volume)
            self.sounds["rail_hit"].set_volume(SOUND_VOLUME_RAIL * self.master_volume)
            self.sounds["pocket"].set_volume(SOUND_VOLUME_POCKET * self.master_volume)
            self.sounds["ball_hit"].set_volume(SOUND_VOLUME_BALL * self.master_volume)
            self.sounds["achievement"].set_volume(SOUND_VOLUME_ACHIEVEMENT * self.master_volume)
            
            print("Звуки успешно загружены")
            
        except pygame.error as e:
            print(f"Ошибка загрузки звуков: {e}")
            print("Продолжаем без звуков")
    
    def play_cue_hit(self, power_factor: float = 1.0) -> None:
        """Воспроизведение звука удара кием с минимальной задержкой."""
        if self.is_muted or "cue_hit" not in self.sounds:
            return
        
        sound = self.sounds["cue_hit"]
        
        # Временно устанавливаем громкость в зависимости от силы удара
        original_volume = sound.get_volume()
        sound.set_volume(original_volume * power_factor)
        
        # Воспроизводим на зарезервированном канале (самый быстрый способ)
        self.channel_cue.play(sound)
        
        # Возвращаем оригинальную громкость
        sound.set_volume(original_volume)
    
    def play_rail_hit(self, impact_speed: float = 1.0) -> None:
        """Воспроизведение звука удара о борт."""
        if self.is_muted or "rail_hit" not in self.sounds:
            return
        
        sound = self.sounds["rail_hit"]
        
        # Ограничиваем громкость
        volume = min(impact_speed * 0.5, 1.0)
        original_volume = sound.get_volume()
        sound.set_volume(original_volume * volume)
        
        # Воспроизводим на своем канале
        self.channel_rail.play(sound)
        
        sound.set_volume(original_volume)
    
    def play_pocket(self) -> None:
        """Воспроизведение звука попадания шара в лузу."""
        if self.is_muted or "pocket" not in self.sounds:
            return
        
        # Просто воспроизводим на своем канале
        self.channel_pocket.play(self.sounds["pocket"])
    
    def play_ball_hit(self, volume_factor: float = 1.0) -> None:
        """Воспроизведение звука соударения шаров."""
        if self.is_muted or "ball_hit" not in self.sounds:
            return
        
        sound = self.sounds["ball_hit"]
        
        # Временно устанавливаем громкость в зависимости от силы удара
        original_volume = sound.get_volume()
        sound.set_volume(original_volume * volume_factor)
        
        # Воспроизводим на зарезервированном канале
        self.channel_ball.play(sound)
        
        # Возвращаем оригинальную громкость
        sound.set_volume(original_volume)

    def play_achievement(self) -> None:
        """Воспроизведение звука достижения."""
        if self.is_muted or "achievement" not in self.sounds:
            return
        
        sound = self.sounds["achievement"]
        self.channel_achievement.play(sound)
    
    def toggle_mute(self) -> bool:
        """Включение/выключение звука.
        
        Returns:
            Новое состояние (True = звук выключен)
        """
        self.is_muted = not self.is_muted
        
        # Устанавливаем громкость каналов
        volume = 0.0 if self.is_muted else 1.0
        self.channel_cue.set_volume(volume)
        self.channel_rail.set_volume(volume)
        self.channel_pocket.set_volume(volume)
        self.channel_ball.set_volume(volume)
        self.channel_achievement.set_volume(volume)
        
        return self.is_muted
    
    def set_master_volume(self, volume: float) -> None:
        """Установка общей громкости.
        
        Args:
            volume: Уровень громкости (0.0 - 1.0)
        """
        self.master_volume = max(0.0, min(1.0, volume))
        
        # Обновляем громкость всех звуков
        if "cue_hit" in self.sounds:
            self.sounds["cue_hit"].set_volume(SOUND_VOLUME_CUE * self.master_volume)
        if "rail_hit" in self.sounds:
            self.sounds["rail_hit"].set_volume(SOUND_VOLUME_RAIL * self.master_volume)
        if "pocket" in self.sounds:
            self.sounds["pocket"].set_volume(SOUND_VOLUME_POCKET * self.master_volume)
        if "ball_hit" in self.sounds:
            self.sounds["ball_hit"].set_volume(SOUND_VOLUME_BALL * self.master_volume)
        if "achievement" in self.sounds:
            self.sounds["achievement"].set_volume(SOUND_VOLUME_ACHIEVEMENT * self.master_volume)
    
    def stop_all(self) -> None:
        """Остановка всех звуков."""
        self.channel_cue.stop()
        self.channel_rail.stop()
        self.channel_pocket.stop()
        self.channel_ball.stop()
        self.channel_achievement.stop()