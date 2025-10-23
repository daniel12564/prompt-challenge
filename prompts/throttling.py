from rest_framework.throttling import UserRateThrottle


class PromptUserSecondThrottle(UserRateThrottle):
    scope = 'prompt_second'


class PromptUserMinuteThrottle(UserRateThrottle):
    scope = 'prompt_minute'
