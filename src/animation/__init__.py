"""
Animation module for creating animated avatars with lip-sync and expressions.
"""

from .lip_sync import Wav2LipAnimator, LipSyncProcessor
from .expression_animator import ExpressionAnimator, FacialExpressionController
from .avatar_animator import AvatarAnimator

__all__ = [
    'Wav2LipAnimator', 'LipSyncProcessor', 
    'ExpressionAnimator', 'FacialExpressionController',
    'AvatarAnimator'
]