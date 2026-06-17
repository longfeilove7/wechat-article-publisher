"""
天气+时间动态配色模块
根据实时天气和发布时间生成赛博朋克风格的配色方案
"""

import base64
import json
import re
import urllib.request
import urllib.parse
from datetime import datetime
from typing import Dict, List, Optional, Tuple

# OpenWeatherMap天气图标 (base64编码)
WEATHER_ICONS = {
    "sunny": "iVBORw0KGgoAAAANSUhEUgAAAGQAAABkCAYAAABw4pVUAAADe0lEQVR4nO3cWahNURzH8a8picg1hqLEC4UMGe6DKfMDhaQkojwpRZQHxZs3PChSui+elGSWkHnMTB5MV0mUISQUrSy6xO24Z6//f+38PnW6t+5t/9Y5v3P2uPZBRERERERERERERERERERERERMRMM6ugl8tnFLWoGqAWGAoMBHoAHePfmgNvgBfATeA6cAZ4XERw5837ilhMo1omTyhGf2AiMB6YArStYKlTG/x+Agiv5mngQs5PNPdC+gDrgQVVLmdsfATHgbXAuQLGV7jmOQ4K6ALUAQ8KKON344CzwDFgeMHLrlqOhcwD7sQiUm7jwurvIrAqYcY/y62QbcCusP00zNwInMpl9Z1TIYeApU7ZtfFT2dsp/6ccCmkZN7STncfRL67CXEvJoZDDDfaAvHUFznuuvrwL2R43rjnpDlwCWnmMybOQWcASx/zGDAY2eAR7FdIe2OmUXanVHqtSr0K2x1JyZ/6m8SikEzDXIbcpwh7XdMtAj0K2OmRWYwfQwirMupDwjptjnFmtbsAkqzDrQqZW8D85mmY1JutCphjnFWW+1cGiZSHtrDeQBaqJp+2TsyxkbImuUP6JyafbspCRhlkpDLEIsSxkgGFWCl0sQiwL6WmYlUIlEyuqZllIB8OsFFpbhFgW8tUwq7QsC8l1hktWLF+k9yV4PRrzxSLEspBnhlkpvLMIsSzknmFWCq8tQiwLuWyYlcIdixDLQo4ZZqVw1CLEspDncfZ5GX2KE/mSs94V3VvSQnYDby2CrAsx+dgnsN8qyLqQa3G6Zpl8Bg5Yjdfj6HmxQ2Y1wu0Kr6zCPAq5XaJd4A/AJstAr/NLi5xy/9Vy60CvQm4Ba5yyK7Unzsky5XkGdmO81y9H4dbqZR7j8iwkXB8ZA9Q7juFvRsUDWXM5XKMYHb5XIINx/BDu5LrrFZ5DIU+BEcCjDMYS5o0d8RxALlfxHsZZKVed8sNxxiDLA8C/yemyatjnHxm/ucFSXbxj6obv0/8ut+vc4TTFujhL8ErirPp4nLEQeJI4q2K5TjwId+YOA2YD9wtedjhruxLoC2wpeNlVy32u7e74mAlMiD97NWE57+KBXthgH8xsr+4XZZn8vCc+VjT4mqYhcXpnmFXfJv5f+G6Uj3F79DJedj0Zr1ZmW4KIiIiIiIiIiIiIiIiIiIiIiIjI/wH4BqdEdDZEJK4oAAAAAElFTkSuQmCC",
    "rainy": "iVBORw0KGgoAAAANSUhEUgAAAGQAAABkCAYAAABw4pVUAAAJ30lEQVR4nO2ce3BU1R3HP+fefT8SQgAbQIu2UGmt0pGp0zJqrVDRFkut2DJj0Tq2VhyL2HacVq1WrX+g1ApVpj4GXwwgqOigHQuUUETFqthO6wvlGRJMAiXZJdns7r23c+7eyDYuIRvuvbs45zOzk2RPzuOe7zm/8zvn/u5FoVAoFAqFQqFQKBQKhUKhUCgUCoVCoVAoFAqFQqFQKBSKTzPC62vr7Oz0tHwrnECk28nddQ1maxsikSj1b6OBC4BzgJOBEc61twNbgUbgReD9I9U3bMFqT66jl4CnpVees4GZwBVAsERrGoAvAxc5f68AngCeq1TLtUpV7AOPOCP/qsOIUYoZwLPAU0CyEo3+dAhiWWAaIGwL/EXgPeCyoyhRzphtwFnuNXJgHCsm6zTgJGCsY/ubHHv/DlhpNB0CATDNkcDfgXoX6hwGrAMmAa+5UN6AqHZBrgRuAj57mPR2kcs8YMbqbhSJWqyObf8UNTX19oxxB9k/rwBRIOvHBVeryTrBGekP9iMG9ig2jd8gxBr98+OXGe2dw2yrJVx1HjWnLb5QjYIcB7wFnDnQDMLITramXfuDyAXfIL+9CaG7fllnAN9zu9BSVKMgcjTWlZNBZDPIdURct4jAyZ/D2NXshSi/dbvAUlSbIPcC48rOpWlo3Z22qQpeOgcrm8PKG263bUI5s3awVJMgsi0/H3xuDS2XwRw3idDkczB2txxaS+RPd9aVq9wopD+qycuSO+qjI5+FYAT9rO8iXtqElU5jdaTtGSMRAR0xJIlIOnu+8r2xU9y84FJUkyDfP+oSNGfC14/G7DiIPqSW4Nlnoo0+yU4z9+zE3PY+xoe70EaOQAQDWGZZopS1tg2GahLkC24UIrAQ2W7CMy9Bn3oFZt0orI/TIJBJE/jrw3Q/+BCBE0chouFyRIm60cb+qCZBXLlY0XMQq/54xMybMeWkyXXJHbyTqGFGEnDhHKKBID1LH0MLDS9nffH8dLyaFvXtrpQi1wU9gJbrRsukDolhp5m2NyZMA/P82QQnfR2zaW85gni+W6/kDPkS8E1gPCBX3c+4UqrsXMvEtlOlOlrTENkuRCSJdsYUsus2lLO4H3Sljf1QCUHkjaKrge9UoO4CQti2xzpxAvoJDZDJQCQykJzbvG6a3ybrD8DzFRWjCJGoQ9QN+dgtHgBPed0mP2fIfGCuj/X1i23Rmt8n9/IWe1hqHSlEMoaorbWPXUp4Xgecu4me4pcg04DrfaprYJiG7ZFFfjQTMbwBq3knxu4dGG+/h4hF0IbXY+XyxUUtALq9bpZfQQ57gJFe11UWcuEPRjD10KFchoF48wWyD87H6upGP2FUsShDgA6vgxz8WENmVJ0YFPYkGDm0nnThkz1of2VOnEbolkWIRAyz5SP7uMWZ4R1+NMsPQS73oY7BUezuWoUdvt6Twho1ntAtf8ZMdZF/b/s9ZstHq6U48uM1fqwh432owz2EQMt2YTaMI3LtL+cZL6+5QYw47lDxK/7hbfVeX19nZ2eLa5s+v5AzRwgZhHeP1ccZGRL21qj4YbK6fKjDXZwdvsh2XarlM7p9DON8vMYPQd7yqRvdxzJrMPJRO+ar9+MxfgjyuJ996DIH/J7hfgiyCnjXh3q8QAZcmH5W6NdZ1tXlZrAsC03TCIVCCHfjrMphid8V+iVIYzlhNKZpEggEiMfj6LpOPBHHLO9WqxtscgKvfcXP097bgRsG8o/BUIhoNMqdt93BlCnnseTRx0kk4gjvvfReXgIm+1VZMX4fv88DvgqscRbMTyBnQiwaZfMrr7Jk5Up2Ne+hcX2jPVNEGa0tRP6ULeBeJzZMxl9lys3sBpW4QSW3ut8CapwQTRkYF5ZHezIxGLTPjoylS5f9OhwKjYxHo4wZM2Y98LRpWnaiJjdtzjrTFylosiaBVqReOp22zeBhBN",
    "snowy": "iVBORw0KGgoAAAANSUhEUgAAAGQAAABkCAYAAABw4pVUAAAGbklEQVR4nO2bC7BVYxSAv6JLk2m8MmhIkSLPibghpBR5FsJFmLxHDOUR45U0JvIYl9vD1DRFI8oz15RHUqiGez2GGSR5REwTk7iFa/6ZtWfWrNnnnnPP3efsfVnfzJ7z//9Ze5//P2vv/19r/Wvjr+U8q3AF8Cy4BJZe5r0bQmhRyuyhcC1VLeqNq3yOdwYIJq71+G/iVClhUyGBio6ivM91fL+rFBtX0D3ArMMbKvq3Jv4DwztWWGrbPYKWAsMF7KjwHXAtOBCqDGyP2t6pUxa8ZU4EYpVwGzpPwscHYJx1AUWX1CDlHlQao8WZQQEW6obVS9Qo6I8OdfruojVPmItM3+OLKqkDpV7g50VfWwNlxRwDWekLVG00OVwxTYmEx3kyMLCukmd7L+8z4zMoNMfQpwWRPXrJE1RnMwsKeqv63KxwHPAX2LG0JyZEEhc2RuD6Zs+JN2B14C1isZq5DANODSmPZHgati2geaeqSQ8LtvAkOBN8zTWHbSVkgn4EBVPwb4Xqynpao9KGTnmPPDQv+iqv8EjMnxW6ep8ipZ0BvMkxnWo/2LHEsipK2Qn4E7YtqDU3eSqrc3dc1mU/4rRqa7KDsiePQ3GQMgMBt4paiRJEQWpqyJQB8TFGwbY5L3znG+XZjjFupjTX0rOSK+kCfmguZ1PXmyYmWtkEjt0cav0JwD9DRtHY2i9jAePeIANmWVhe/2Fb8kdbKgkHayRjwMXAf8mkNuN7G+5gJ7ieO4Qaw0zfvAPAk63gX8ARyW45pB+acCj4th0bE0QyyctPdDhsid2dwwRmMBfS9EJo7RtbULHizivERI+wm5P48yVgPjgIWm3f7RS8VUbkomPF13Aivz9On6PN+XlLRjWfWyxxGxRhy0hRJqDybwP/JdcNpmiMUUsVF8jllKZqbsg0SEKWsk8JTU7wF2Ea89OIRnAQcp+R9KPeimSFshwbH7HNhJTE4b0dWEfY1hwEeqbZJSBiJzTdiFVW2jlDIi1smxRJ7AbmJhBb8otemKDCikQf6QQtlo5OJMXOuHbI6RsaySJyd1smBlHQ+cGeOkxbGpwD9YU+jC3k/60a6Z10+UtBVyu8SPgpn6o4RCzgD2MY4bMq1VG8UNN6GXEF4Zbc4bY9apiOCzDAAekI2txdKPWTGyZSPtKatKlXcALpYj8BvwgijpRAmnWHrKmjJNFuO4MEwvMRDmSVbK6bJj2DlGNnBUskNsHmkrJNyN9+b4rqME/uyeRhwjC5AZKkc+Fhc9mgRIe8oaL7uDwVpaLhtTG/KcUy8W0fwmZOokNjUvz7XCevSxJNpNlymsKs85JSULe+r1as+7axOOW6OYyTOkPltCIm8BHZTcCJUmFKIAR0qIvlPMNStkjXktwfG0iKwEF9vL1BXu7B1zyExVyogIyntV1b+LWZTfk4hALmrlnC6JjqhIsqCQAeJf3GaCe9bHqCOeQszaRabeaK5fJWGaUcUOIinSVkiwrJ6P6UdtzOJaS37a5FBQvRwRq8yTFfGI5IOlRtoK+V3M24h1YgkNMXP+O8DXMedXSjglorMymy1aoSHWdYOETD41crnC/2UhbYUEK+ciYC3wpGSFzJe7VDtzNpKLbEzZKDDik8SZwfYa/UXJB0iuV7DurgTebeGYWkQWrKxFkmmi6WHqdnrpa5IgLFPlZpui2pdLNCB6dUFvWk0wucCpkdVEuT6q/K142hGnyBSWj8mS5xuxxUx7mUzAzqpCflHllcoiqhSfQi/cjTnKgfvMfvrLqrw28V4nQFaTrW+W9zy2SI",
    "cloudy": "iVBORw0KGgoAAAANSUhEUgAAAGQAAABkCAYAAABw4pVUAAADDElEQVR4nO3bT4hNYRjH8e8YIqPLICSR/NtoShQKK5qJbOxIig3Z+FuUWCglTFiIBSn/diwoGxY0SGOnxAIloUgyG8bI6K136qo73TO35znnPeP3qdnMnfu8zzm/O+e85z3nIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIqXW5NF8T89365ITgE3AamAu0AL0AR+BZ8B14Ln1oFlUKuNN66UeyFLgELAWaK7zty+A08Alq8Gz+J8COQAcb+B9T4H20IZFE/VYBzLCo0kDtxsMI1gGhE/E4qS2KKMUA7kJrDeocw+Yb1AnV6kFshPYYFSrFbhhVCs3KQXSBpwzrhkOW3uNa7pKKZAwrfVwBJhc7KZll0ogYUq70al2mAZ1ONU2l0og64CZjvWX1Phdc4qTmlQaWu5cf2AKvAi4AnTHq/z3wEPgAjDHuYdMRqbQBDDbuX4FOAwcrfHadGAVsB3YHJdhCpNKIOOc67fFn3quxQnAWed+BpXKIetrAj0MOAOsLGrwIgOZVHXc/lZgH7VsK2rgvBcXw7L5LmALMC9+IPqBX8Boj14a9BOYBXyu9/ayLi6OBU7GQ9MxYEHV2E2JhRGMGWSq7C6Pk3q4uXS/hKuvLUUM6h1ICOMVMNV5HA/vihjUM5BwJdxV0jA+xFvE4d5KL/AynlfceQayB1iYx0Y4mAg8iecS4t3HW8BF4LHnwF6zrFHAW2CGR/2CXa6eFpdllrV1mIZB3LYur33nFUi7U91UrABOePTiFUghc/ic7YsnfVNegbSmuAcd7LcumepjQGWRZQV5SLwC+VKq3dq4KdYFvQLpdqqbGvP95xXIXae6qemz7scrkKvAG6faKflk3YvnSb3TsXYqHln34RnIeeCBY/2i/QZOWffgPe3tKGoZOwcHgdfWw3gH0hvvDg63/5ROr0NyHheGIZQ18bko8++65ewHsNvjCn1A3g85hJtWO+KD1dOq7jf0e/RhIHxg/8SnYu7ELxH9880s6+V3ERERERERERERERERERERERERERERERGRoQD+AsqjaPphCrlmAAAAAElFTkSuQmCC",
    "foggy": "iVBORw0KGgoAAAANSUhEUgAAAGQAAABkCAYAAABw4pVUAAACUUlEQVR4nO3aTYiNURjA8f81ykc+RykWVuzERllIysZQYmnH2oKi2Ngoa9kqydpGLDQjq1nYCGVBTREWjHwtRETSW2dqRvfeuh/nnMfc/69ud/We53nvc8+5zz3nRZIkSZIkSZIkSZIkSZIkSZIkSZIWrVbOG5uYODTI5TuBaWAN8LWP61cDn4G9wLNBEvnX5OTdYQ63wNJsIw9ufyoG6cPtx3gaZ6gFySlyQa4Cu4FtwJc+rl8PzADXM+SWTeSCfAeOBcijqCUjdK//BQsSTMklaxdwCfgN/Cz8MaxKHdcp4EPh2D0pWZAzwIGC8dp5A5yvnENXJQtyD9gDfEyzpKRlwApgqnDcnpUsyI30Uhf+qAdjQYKJ+sdwHXAEWFmhI+uk+fIuBx4Aj3MFiVqQC8DZAHm0MwtsyjV41CXrbYAcOnmXc/CoM+QycDu1qqVb5E6ao4ox4HXOIJE3F18EyKE4u6xgcs+Q7cDBtJX+J8itt9LBV7MkPg+QzwK5C3IL2Jo5Rr8Op62cUHIvWTPRbniel2EymSf3DDkK7Eibe1G6pbkv4dPKebSVuyC/gEeZYywqdlnB1P4fshY4DWxInVgErfT40E3gful8ahfkCnCicg6dHAe2AO9LBq29ZL2qHL+b5rj3U+mgtWfIReAOsBn4UTmXOa3UFT6s0RlG2Mt6kl4jD7useKLu9m4ETqalY9gnhmPpJPLaKO5l9as5LTyXOUbz4N6+zDF6FrUgs+n9W4Zd4lZ6kjFyhydJkiRJkiRJkiRJkiRJkiRJkiRpYMBfS4pFdt7boNAAAAAASUVORK5CYII=",
    "stormy": "iVBORw0KGgoAAAANSUhEUgAAAGQAAABkCAYAAABw4pVUAAAK40lEQVR4nO2cC3BU1R3HP+fefT8SQgAbQIu2UGmt0pGp0zJqrVDRFkut2DJj0Tq2VhyL2HacVq1WrX+g1ApVpj4GXwwgqOigHQuUUETFqthO6wvlGRJMAiXZJdns7r23c+7eyDYuIRvuvbs45zOzk2RPzuOe7zm/8zvn/u5FoVAoFAqFQqFQKBQKhUKhUCgUCoVCoVAoFAqFQqFQKBSKTzPC62vr7Oz0tHwrnECk28nddQ1maxsikSj1b6OBC4BzgJOBEc61twNbgUbgReD9I9U3bMFqT66jl4CnpVees4GZwBVAsERrGoAvAxc5f68AngCeq1TLtUpV7AOPOCP/qsOIUYoZwLPAU0CyEo3+dAhiWWAaIGwL/EXgPeCyoyhRzphtwFnuNXJgHCsm6zTgJGCsY/ubHHv/DlhpNB0CATDNkcDfgXoX6hwGrAMmAa+5UN6AqHZBrgRuAj57mPR2kcs8YMbqbhSJWqyObf8UNTX19oxxB9k/rwBRIOvHBVeryTrBGekP9iMG9ig2jd8gxBr98+OXGe2dw2yrJVx1HjWnLb5QjYIcB7wFnDnQDMLITramXfuDyAXfIL+9CaG7fllnAN9zu9BSVKMgcjTWlZNBZDPIdURct4jAyZ/D2NXshSi/dbvAUlSbIPcC48rOpWlo3Z22qQpeOgcrm8PKG263bUI5s3awVJMgsi0/H3xuDS2XwRw3idDkczB2txxaS+RPd9aVq9wopD+qycuSO+qjI5+FYAT9rO8iXtqElU5jdaTtGSMRAR0xJIlIOnu+8r2xU9y84FJUkyDfP+oSNGfC14/G7DiIPqSW4Nlnoo0+yU4z9+zE3PY+xoe70EaOQAQDWGZZopS1tg2GahLkC24UIrAQ2W7CMy9Bn3oFZt0orI/TIJBJE/jrw3Q/+BCBE0chouFyRIm60cb+qCZBXLlY0XMQq/54xMybMeWkyXXJHbyTqGFGEnDhHKKBID1LH0MLDS9nffH8dLyaFvXtrpQi1wU9gJbrRsukDolhp5m2NyZMA/P82QQnfR2zaW85gni+W6/kDPkS8E1gPCBX3c+4UqrsXMvEtlOlOlrTENkuRCSJdsYUsus2lLO4H3Sljf1QCUHkjaKrge9UoO4CQti2xzpxAvoJDZDJQCQykJzbvG6a3ybrD8DzFRWjCJGoQ9QN+dgtHgBPed0mP2fIfGCuj/X1i23Rmt8n9/IWe1hqHSlEMoaorbWPXUp4Xgecu4me4pcg04DrfaprYJiG7ZFFfjQTMbwBq3knxu4dGG+/h4hF0IbXY+XyxUUtALq9bpZfQQ57gJFe11UWcuEPRjD10KFchoF48wWyD87H6upGP2FUsShDgA6vgxz8WENmVJ0YFPYkGDm0nnThkz1of2VOnEbolkWIRAyz5SP7uMWZ4R1+NMsPQS73oY7BUezuWoUdvt6Twho1ntAtf8ZMdZF/b/s9ZstHq6U48uM1fqwh432owz2EQMt2YTaMI3LtL+cZL6+5QYw47lDxK/7hbfVeX19nZ2eLa5s+v5AzRwgZhHeP1ccZGRL21qj4YbK6fKjDXZwdvsh2XarlM7p9DON8vMYPQd7yqRvdxzJrMPJRO+ar9+MxfgjyuJ996DIH/J7hfgiyCnjXh3q8QAZcmH5W6NdZ1tXlZrAsC03TCIVCCHfjrMphid8V+iVIYzlhNKZpEggEiMfj6LpOPBHHLO9WqxtscgKvfcXP097bgRsG8o/BUIhoNMqdt93BlCnnseTRx0kk4gjvvfReXgIm+1VZMX4fv88DvgqscRbMTyBnQiwaZfMrr7Jk5Up2Ne+hcX2jPVNEGa0tRP6ULeBeJzZMxl9lys3sBpW4QSW3ut8CapwQTRkYF5ZHezIxGLTPjoylS5f9OhwKjYxHo4wZM2Y98LRpWnaiJjdtzjrTFylosiaBVqReOp22zeBhBN",
}

def get_weather_icon_base64(condition: str) -> str:
    """获取天气图标的base64编码"""
    return WEATHER_ICONS.get(condition, WEATHER_ICONS["sunny"])


def get_weather(city: str = None) -> Dict:
    """
    从 wttr.in 获取天气数据（免费，无需API key）
    
    Args:
        city: 城市名，None则自动定位
    
    Returns:
        {
            "condition": "sunny" | "cloudy" | "rainy" | "snowy" | "foggy" | "stormy",
            "temp": int,  # 当前温度
            "temp_min": int,  # 最低温度
            "temp_max": int,  # 最高温度
            "description": str,  # 天气描述
            "icon": str,  # 天气emoji
            "city": str,  # 城市名
        }
    """
    try:
        # 自动定位
        if city is None:
            from auto_location import get_auto_city
            city = get_auto_city()
        
        encoded_city = urllib.parse.quote(city, safe='')
        url = f"https://wttr.in/{encoded_city}?format=j1"
        req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
        
        current = data.get("current_condition", [{}])[0]
        temp = int(current.get("temp_C", 20))
        weather_code = int(current.get("weatherCode", 1000))
        
        # 从 forecast 获取最低/最高温度
        forecast = data.get("weather", [{}])[0]
        temp_min = int(forecast.get("mintempC", temp))
        temp_max = int(forecast.get("maxtempC", temp))
        
        # 映射天气代码到通用条件
        condition = _map_weather_code(weather_code)
        icon = _get_weather_icon(condition)
        # 使用准确的中文描述（不依赖API翻译）
        desc_cn = _get_weather_desc_cn(weather_code)
        
        return {
            "condition": condition,
            "temp": temp,
            "temp_min": temp_min,
            "temp_max": temp_max,
            "description": desc_cn,
            "icon": icon,
            "city": city,
        }
    except Exception as e:
        # 失败时返回默认晴天
        return {
            "condition": "sunny",
            "temp": 22,
            "temp_min": 18,
            "temp_max": 26,
            "description": "晴",
            "icon": "☀️",
            "city": city or "",
        }


def _map_weather_code(code: int) -> str:
    """将 wttr.in 天气代码映射到通用条件
    
    wttr.in 天气代码参考:
    113: 晴, 116: 局部多云, 119: 多云, 122: 阴天
    143: 雾, 248: 雾, 260: 冻雾
    176, 263, 266, 293, 296, 299, 302, 305, 308, 311, 314, 353, 356, 359: 雨
    179, 227, 230, 317, 320, 323, 326, 329, 332, 335, 338, 350, 362, 365, 368, 371, 374, 377: 雪
    200, 386, 389, 392, 395: 雷暴
    """
    # 晴天
    if code in (113,):
        return "sunny"
    # 多云（包括局部多云、多云、阴天）
    elif code in (116, 119, 122):
        return "cloudy"
    # 雾
    elif code in (143, 248, 260):
        return "foggy"
    # 雨
    elif code in (176, 263, 266, 281, 284, 293, 296, 299, 302, 305, 308, 311, 314, 353, 356, 359):
        return "rainy"
    # 雪
    elif code in (179, 227, 230, 317, 320, 323, 326, 329, 332, 335, 338, 350, 362, 365, 368, 371, 374, 377):
        return "snowy"
    # 雷暴
    elif code in (200, 386, 389, 392, 395):
        return "stormy"
    # 其他（默认多云）
    else:
        return "cloudy"


def _get_weather_desc_cn(code: int) -> str:
    """根据天气代码返回准确的中文描述"""
    desc_map = {
        113: "晴",
        116: "局部多云",
        119: "多云",
        122: "阴天",
        143: "雾",
        176: "小雨",
        200: "雷阵雨",
        227: "吹雪",
        230: "暴风雪",
        248: "雾",
        260: "冻雾",
        263: "小雨",
        266: "小雨",
        281: "冻雨",
        284: "冻雨",
        293: "小雨",
        296: "小雨",
        299: "中雨",
        302: "中雨",
        305: "大雨",
        308: "暴雨",
        311: "冻雨",
        314: "冻雨",
        317: "雨夹雪",
        320: "雨夹雪",
        323: "小雪",
        326: "小雪",
        329: "中雪",
        332: "中雪",
        335: "大雪",
        338: "暴雪",
        350: "冰粒",
        353: "阵雨",
        356: "大阵雨",
        359: "特大暴雨",
        362: "雨夹雪",
        365: "雨夹雪",
        368: "小雪",
        371: "大雪",
        374: "冰粒",
        377: "冰粒",
        386: "雷阵雨",
        389: "雷暴大雨",
        392: "雷阵雪",
        395: "雷暴大雪",
    }
    return desc_map.get(code, "多云")


def _get_weather_icon(condition: str) -> str:
    """获取天气对应的emoji图标"""
    icons = {
        "sunny": "☀️",
        "cloudy": "⛅",
        "rainy": "🌧️",
        "snowy": "❄️",
        "foggy": "🌁",
        "stormy": "⛈️",
    }
    return icons.get(condition, "🌤️")


def get_time_period(hour: int) -> str:
    """
    根据小时判断时间段
    
    Returns:
        "morning" | "noon" | "evening" | "night"
    """
    if 5 <= hour < 11:
        return "morning"
    elif 11 <= hour < 14:
        return "noon"
    elif 14 <= hour < 19:
        return "evening"
    else:
        return "night"


def get_time_period_cn(period: str) -> str:
    """获取时间段中文名称"""
    names = {
        "morning": "早课",
        "noon": "午课",
        "evening": "晚课",
        "night": "夜间",
    }
    return names.get(period, "早课")


def generate_palette(weather: Dict, hour: int = None) -> Dict:
    """
    根据天气和时间生成动态配色方案
    
    Returns:
        {
            "name": str,  # 配色方案名称
            "primary": str,  # 主色
            "accent": str,  # 强调色
            "gradient": List[str],  # 渐变色列表
            "glow": str,  # 发光色 (rgba)
            "bg_tint": str,  # 背景色调
            "text_accent": str,  # 强调文字色
        }
    """
    if hour is None:
        hour = datetime.now().hour
    
    condition = weather.get("condition", "sunny")
    temp = weather.get("temp", 22)
    
    # 基础配色表（天气 × 时间）
    palettes = {
        # 晴天
        ("sunny", "morning"): {
            "name": "晨光金",
            "primary": "#ff9500",
            "accent": "#ffd700",
            "gradient": ["#ff9500", "#ffd700", "#ff6b00"],
            "glow": "rgba(255,149,0,0.25)",
            "bg_tint": "rgba(255,215,0,0.05)",
            "text_accent": "#e67e00",
        },
        ("sunny", "noon"): {
            "name": "烈日橙",
            "primary": "#ff6b35",
            "accent": "#ff9f1c",
            "gradient": ["#ff6b35", "#ff9f1c", "#ffd700"],
            "glow": "rgba(255,107,53,0.25)",
            "bg_tint": "rgba(255,159,28,0.05)",
            "text_accent": "#e55a2b",
        },
        ("sunny", "evening"): {
            "name": "夕阳红",
            "primary": "#ff4500",
            "accent": "#ff6b6b",
            "gradient": ["#ff4500", "#ff6b6b", "#ffd700"],
            "glow": "rgba(255,69,0,0.25)",
            "bg_tint": "rgba(255,107,107,0.05)",
            "text_accent": "#e63e00",
        },
        ("sunny", "night"): {
            "name": "星空金",
            "primary": "#ffd700",
            "accent": "#ffec8b",
            "gradient": ["#ffd700", "#ffec8b", "#ffa500"],
            "glow": "rgba(255,215,0,0.2)",
            "bg_tint": "rgba(255,215,0,0.03)",
            "text_accent": "#e6c200",
        },
        
        # 阴天
        ("cloudy", "morning"): {
            "name": "薄雾蓝",
            "primary": "#5b9bd5",
            "accent": "#87ceeb",
            "gradient": ["#5b9bd5", "#87ceeb", "#b0c4de"],
            "glow": "rgba(91,155,213,0.2)",
            "bg_tint": "rgba(135,206,235,0.05)",
            "text_accent": "#4a8ac4",
        },
        ("cloudy", "noon"): {
            "name": "云层银",
            "primary": "#708090",
            "accent": "#b0c4de",
            "gradient": ["#708090", "#b0c4de", "#c0c0c0"],
            "glow": "rgba(112,128,144,0.2)",
            "bg_tint": "rgba(176,196,222,0.05)",
            "text_accent": "#5a6a7a",
        },
        ("cloudy", "evening"): {
            "name": "暮色紫",
            "primary": "#9370db",
            "accent": "#ba55d3",
            "gradient": ["#9370db", "#ba55d3", "#dda0dd"],
            "glow": "rgba(147,112,219,0.2)",
            "bg_tint": "rgba(186,85,211,0.05)",
            "text_accent": "#7a5cc0",
        },
        ("cloudy", "night"): {
            "name": "夜空灰",
            "primary": "#6a5acd",
            "accent": "#9370db",
            "gradient": ["#6a5acd", "#9370db", "#b19cd9"],
            "glow": "rgba(106,90,205,0.2)",
            "bg_tint": "rgba(147,112,219,0.03)",
            "text_accent": "#5a4abf",
        },
        
        # 雨天
        ("rainy", "morning"): {
            "name": "春雨青",
            "primary": "#00bcd4",
            "accent": "#4dd0e1",
            "gradient": ["#00bcd4", "#4dd0e1", "#80deea"],
            "glow": "rgba(0,188,212,0.25)",
            "bg_tint": "rgba(77,208,225,0.05)",
            "text_accent": "#00a0b4",
        },
        ("rainy", "noon"): {
            "name": "雨幕蓝",
            "primary": "#0288d1",
            "accent": "#29b6f6",
            "gradient": ["#0288d1", "#29b6f6", "#4fc3f7"],
            "glow": "rgba(2,136,209,0.25)",
            "bg_tint": "rgba(41,182,246,0.05)",
            "text_accent": "#0277bd",
        },
        ("rainy", "evening"): {
            "name": "夜雨蓝",
            "primary": "#1565c0",
            "accent": "#42a5f5",
            "gradient": ["#1565c0", "#42a5f5", "#64b5f6"],
            "glow": "rgba(21,101,192,0.25)",
            "bg_tint": "rgba(66,165,245,0.05)",
            "text_accent": "#0d47a1",
        },
        ("rainy", "night"): {
            "name": "深海蓝",
            "primary": "#0d47a1",
            "accent": "#1976d2",
            "gradient": ["#0d47a1", "#1976d2", "#42a5f5"],
            "glow": "rgba(13,71,161,0.2)",
            "bg_tint": "rgba(25,118,210,0.03)",
            "text_accent": "#0a3d8f",
        },
        
        # 雪天
        ("snowy", "morning"): {
            "name": "初雪白",
            "primary": "#e0e0e0",
            "accent": "#ffffff",
            "gradient": ["#e0e0e0", "#f5f5f5", "#ffffff"],
            "glow": "rgba(224,224,224,0.3)",
            "bg_tint": "rgba(245,245,245,0.1)",
            "text_accent": "#9e9e9e",
        },
        ("snowy", "noon"): {
            "name": "冰晶蓝",
            "primary": "#b3e5fc",
            "accent": "#e1f5fe",
            "gradient": ["#b3e5fc", "#e1f5fe", "#ffffff"],
            "glow": "rgba(179,229,252,0.3)",
            "bg_tint": "rgba(225,245,254,0.1)",
            "text_accent": "#81d4fa",
        },
        ("snowy", "evening"): {
            "name": "暮雪紫",
            "primary": "#ce93d8",
            "accent": "#e1bee7",
            "gradient": ["#ce93d8", "#e1bee7", "#f3e5f5"],
            "glow": "rgba(206,147,216,0.25)",
            "bg_tint": "rgba(225,190,231,0.05)",
            "text_accent": "#ab47bc",
        },
        ("snowy", "night"): {
            "name": "极光绿",
            "primary": "#69f0ae",
            "accent": "#b9f6ca",
            "gradient": ["#69f0ae", "#b9f6ca", "#e8f5e9"],
            "glow": "rgba(105,240,174,0.2)",
            "bg_tint": "rgba(185,246,202,0.03)",
            "text_accent": "#00e676",
        },
        
        # 雾天
        ("foggy", "morning"): {
            "name": "晨雾灰",
            "primary": "#90a4ae",
            "accent": "#b0bec5",
            "gradient": ["#90a4ae", "#b0bec5", "#cfd8dc"],
            "glow": "rgba(144,164,174,0.2)",
            "bg_tint": "rgba(176,190,197,0.05)",
            "text_accent": "#78909c",
        },
        ("foggy", "noon"): {
            "name": "迷雾银",
            "primary": "#78909c",
            "accent": "#a0b0b8",
            "gradient": ["#78909c", "#a0b0b8", "#c0c8cc"],
            "glow": "rgba(120,144,156,0.2)",
            "bg_tint": "rgba(160,176,184,0.05)",
            "text_accent": "#607d8b",
        },
        ("foggy", "evening"): {
            "name": "暮雾紫",
            "primary": "#7e57c2",
            "accent": "#9575cd",
            "gradient": ["#7e57c2", "#9575cd", "#b39ddb"],
            "glow": "rgba(126,87,194,0.2)",
            "bg_tint": "rgba(149,117,205,0.05)",
            "text_accent": "#673ab7",
        },
        ("foggy", "night"): {
            "name": "夜雾蓝",
            "primary": "#5c6bc0",
            "accent": "#7986cb",
            "gradient": ["#5c6bc0", "#7986cb", "#9fa8da"],
            "glow": "rgba(92,107,192,0.2)",
            "bg_tint": "rgba(121,134,203,0.03)",
            "text_accent": "#3f51b5",
        },
        
        # 雷暴
        ("stormy", "morning"): {
            "name": "雷暴橙",
            "primary": "#ff6f00",
            "accent": "#ff8f00",
            "gradient": ["#ff6f00", "#ff8f00", "#ffa000"],
            "glow": "rgba(255,111,0,0.3)",
            "bg_tint": "rgba(255,143,0,0.05)",
            "text_accent": "#e65100",
        },
        ("stormy", "noon"): {
            "name": "闪电黄",
            "primary": "#ffd600",
            "accent": "#ffea00",
            "gradient": ["#ffd600", "#ffea00", "#ffff00"],
            "glow": "rgba(255,214,0,0.3)",
            "bg_tint": "rgba(255,234,0,0.05)",
            "text_accent": "#f9a825",
        },
        ("stormy", "evening"): {
            "name": "雷云紫",
            "primary": "#7c4dff",
            "accent": "#b388ff",
            "gradient": ["#7c4dff", "#b388ff", "#d1c4e9"],
            "glow": "rgba(124,77,255,0.25)",
            "bg_tint": "rgba(179,136,255,0.05)",
            "text_accent": "#651fff",
        },
        ("stormy", "night"): {
            "name": "暗夜雷",
            "primary": "#6200ea",
            "accent": "#7c4dff",
            "gradient": ["#6200ea", "#7c4dff", "#b388ff"],
            "glow": "rgba(98,0,234,0.2)",
            "bg_tint": "rgba(124,77,255,0.03)",
            "text_accent": "#4a00b0",
        },
    }
    
    time_period = get_time_period(hour)
    key = (condition, time_period)
    palette = palettes.get(key, palettes[("sunny", "morning")])
    
    # 根据温度微调（高温偏暖，低温偏冷）
    if temp > 30:
        # 高温：增加暖色成分
        palette = _adjust_warmth(palette, 0.1)
    elif temp < 10:
        # 低温：增加冷色成分
        palette = _adjust_warmth(palette, -0.1)
    
    return palette


def _adjust_warmth(palette: Dict, factor: float) -> Dict:
    """微调配色方案的冷暖度"""
    # 简单实现：返回原方案
    # TODO: 实现颜色混合算法
    return palette


def generate_weather_banner(weather: Dict, palette: Dict, city: str = "") -> str:
    """
    生成天气主题全宽 banner（文章顶部装饰）
    6种天气 × 不同视觉效果，纯CSS实现（微信兼容）
    """
    condition = weather.get("condition", "sunny")
    temp = weather.get("temp", 22)
    temp_min = weather.get("temp_min", temp)
    temp_max = weather.get("temp_max", temp)
    desc = weather.get("description", "晴")
    icon = weather.get("icon", "☀️")
    if not city:
        city = weather.get("city", "")
    city_prefix = f"{city} · " if city else ""
    # 温度范围显示：如果最低/最高温度不同则显示范围，否则只显示当前温度
    if temp_min != temp_max:
        temp_display = f"{temp_min}°C ~ {temp_max}°C"
    else:
        temp_display = f"{temp}°C"
    primary = palette.get("primary", "#4a90d9")
    icon_html = f'<span style="font-size:40px;line-height:1;">{icon}</span>'
    gradient = palette.get("gradient", ["#4a90d9", "#7ec8e3", "#87ceeb"])
    gradient_str = ",".join(gradient)

    if condition == "sunny":
        # 蓝天白云 + 太阳图标
        banner = f'''<section style="margin:0 0 1.5em;border-radius:16px;overflow:hidden;position:relative;">
<div style="background:linear-gradient(180deg,#87ceeb 0%,#b8e4f9 40%,#e8f4fd 70%,#f0f8ff 100%);padding:2.5em 1.5em 2em;text-align:center;position:relative;min-height:140px;">
<p style="margin:0 0 0.8em;font-size:14px;color:#1a5276;font-weight:600;text-align:center;text-indent:0;letter-spacing:0.5px;position:relative;z-index:1;">👆 点击上方蓝字关注我，获取更多干货</p>
<div style="margin:0 auto 10px;">{icon_html}</div>
<div style="position:absolute;top:35px;left:10%;width:70px;height:28px;background:#fff;border-radius:20px;opacity:0.7;"></div>
<div style="position:absolute;top:28px;left:18%;width:50px;height:22px;background:#fff;border-radius:20px;opacity:0.5;"></div>
<p style="margin:0.3em 0 0;font-size:14px;color:#2c3e50;text-indent:0;letter-spacing:1px;">{city_prefix}{desc} · {temp_display}</p>
<p style="margin:0.2em 0 0;font-size:11px;color:#5d6d7e;text-indent:0;">☀ 今日天气晴朗，适合学习</p>
</div></section>
<style>@keyframes sunny-pulse {{ 0%,100% {{ transform:translate(-50%,-50%) scale(1); opacity:0.5; }} 50% {{ transform:translate(-50%,-50%) scale(1.2); opacity:0.8; }} }}</style>'''

    elif condition == "rainy":
        # 灰暗天空 + 雨天图标
        banner = f'''<section style="margin:0 0 1.5em;border-radius:16px;overflow:hidden;position:relative;">
<div style="background:linear-gradient(180deg,#4a5568 0%,#718096 30%,#a0aec0 60%,#cbd5e0 100%);padding:2.5em 1.5em 2em;text-align:center;position:relative;min-height:140px;">
<p style="margin:0 0 0.8em;font-size:14px;color:rgba(255,255,255,0.95);font-weight:600;text-align:center;text-indent:0;letter-spacing:0.5px;position:relative;z-index:1;">👆 点击上方蓝字关注我，获取更多干货</p>
<div style="margin:0 auto 10px;">{icon_html}</div>
<p style="margin:0.3em 0 0;font-size:14px;color:rgba(255,255,255,0.95);text-indent:0;position:relative;z-index:1;">{city_prefix}{desc} · {temp_display}</p>
<p style="margin:0.2em 0 0;font-size:11px;color:rgba(255,255,255,0.85);text-indent:0;position:relative;z-index:1;">🌧 雨天读书日，AI学习不打烊</p>
</div></section>'''

    elif condition == "snowy":
        # 淡蓝白天空 + 雪天图标
        banner = f'''<section style="margin:0 0 1.5em;border-radius:16px;overflow:hidden;position:relative;">
<div style="background:linear-gradient(180deg,#e8f0fe 0%,#d6e4f7 30%,#c8d8ef 50%,#f0f4fa 100%);padding:2.5em 1.5em 2em;text-align:center;position:relative;min-height:140px;">
<p style="margin:0 0 0.8em;font-size:14px;color:#2c3e50;font-weight:600;text-align:center;text-indent:0;letter-spacing:0.5px;position:relative;z-index:1;">👆 点击上方蓝字关注我，获取更多干货</p>
<div style="margin:0 auto 10px;">{icon_html}</div>
<p style="margin:0.3em 0 0;font-size:14px;color:#34495e;text-indent:0;position:relative;z-index:1;">{city_prefix}{desc} · {temp_display}</p>
<p style="margin:0.2em 0 0;font-size:11px;color:#5d6d7e;text-indent:0;position:relative;z-index:1;">❄ 雪落无声，代码有痕</p>
</div></section>'''

    elif condition == "cloudy":
        # 柔和灰蓝天空 + 多云图标
        banner = f'''<section style="margin:0 0 1.5em;border-radius:16px;overflow:hidden;position:relative;">
<div style="background:linear-gradient(180deg,#b0c4de 0%,#c8d6e5 35%,#dfe6ed 65%,#ecf0f5 100%);padding:2.5em 1.5em 2em;text-align:center;position:relative;min-height:140px;">
<p style="margin:0 0 0.8em;font-size:14px;color:#2c3e50;font-weight:600;text-align:center;text-indent:0;letter-spacing:0.5px;position:relative;z-index:2;">👆 点击上方蓝字关注我，获取更多干货</p>
<div style="position:absolute;top:20px;left:8%;width:90px;height:32px;background:rgba(255,255,255,0.6);border-radius:20px;z-index:0;"></div>
<div style="position:absolute;top:14px;left:15%;width:60px;height:25px;background:rgba(255,255,255,0.45);border-radius:20px;z-index:0;"></div>
<div style="position:absolute;top:45px;right:8%;width:80px;height:30px;background:rgba(255,255,255,0.5);border-radius:20px;z-index:0;"></div>
<div style="position:absolute;top:40px;right:15%;width:55px;height:22px;background:rgba(255,255,255,0.35);border-radius:20px;z-index:0;"></div>
<div style="margin:0 auto 10px;position:relative;z-index:1;">{icon_html}</div>
<p style="margin:0.3em 0 0;font-size:14px;color:#34495e;text-indent:0;position:relative;z-index:1;">{city_prefix}{desc} · {temp_display}</p>
<p style="margin:0.2em 0 0;font-size:11px;color:#5d6d7e;text-indent:0;position:relative;z-index:1;">⛅ 多云转晴，心情正好</p>
</div></section>'''

    elif condition == "foggy":
        # 雾气弥漫 + 雾天图标
        banner = f'''<section style="margin:0 0 1.5em;border-radius:16px;overflow:hidden;position:relative;">
<div style="background:linear-gradient(180deg,#d5d5d5 0%,#e0e0e0 20%,#ebebeb 45%,#f2f2f2 70%,#f8f8f8 100%);padding:2.5em 1.5em 2em;text-align:center;position:relative;min-height:140px;">
<p style="margin:0 0 0.8em;font-size:14px;color:#2c3e50;font-weight:600;text-align:center;text-indent:0;letter-spacing:0.5px;position:relative;z-index:1;">👆 点击上方蓝字关注我，获取更多干货</p>
<div style="position:absolute;top:30px;left:0;right:0;height:40px;background:linear-gradient(180deg,transparent,rgba(200,200,200,0.3),transparent);"></div>
<div style="position:absolute;top:60px;left:0;right:0;height:30px;background:linear-gradient(180deg,transparent,rgba(190,190,190,0.2),transparent);"></div>
<div style="margin:0 auto 10px;">{icon_html}</div>
<p style="margin:0.3em 0 0;font-size:14px;color:#34495e;text-indent:0;position:relative;z-index:1;">{city_prefix}{desc} · {temp_display}</p>
<p style="margin:0.2em 0 0;font-size:11px;color:#5d6d7e;text-indent:0;position:relative;z-index:1;">🌫 雾里看花，不如代码看真</p>
</div></section>'''

    elif condition == "stormy":
        # 暗沉天空 + 雷暴图标
        flash_rgba = f"rgba({int(primary[1:3],16)},{int(primary[3:5],16)},{int(primary[5:7],16)},0.15)"
        banner = f'''<section style="margin:0 0 1.5em;border-radius:16px;overflow:hidden;position:relative;">
<div style="background:linear-gradient(180deg,#1a1a2e 0%,#2d2d44 30%,#4a4a5a 60%,#6b6b7b 100%);padding:2.5em 1.5em 2em;text-align:center;position:relative;min-height:140px;">
<p style="margin:0 0 0.8em;font-size:14px;color:rgba(255,255,255,0.95);font-weight:600;text-align:center;text-indent:0;letter-spacing:0.5px;position:relative;z-index:1;">👆 点击上方蓝字关注我，获取更多干货</p>
<div style="position:absolute;top:0;left:0;right:0;bottom:0;background:radial-gradient(ellipse at 60% 20%,{flash_rgba},transparent 60%);"></div>
<div style="margin:0 auto 10px;">{icon_html}</div>
<p style="margin:0.3em 0 0;font-size:14px;color:rgba(255,255,255,0.95);text-indent:0;position:relative;z-index:1;">{city_prefix}{desc} · {temp_display}</p>
<p style="margin:0.2em 0 0;font-size:11px;color:rgba(255,255,255,0.75);text-indent:0;position:relative;z-index:1;">⛈ 风雨无阻，学习不止</p>
</div></section>'''

    else:
        # 兜底：使用 palette 渐变
        banner = f'''<section style="margin:0 0 1.5em;border-radius:16px;overflow:hidden;">
<div style="background:linear-gradient(135deg,{gradient_str});padding:2em 1.5em;text-align:center;">
<p style="margin:0 0 0.8em;font-size:14px;color:rgba(255,255,255,0.95);font-weight:600;text-align:center;text-indent:0;letter-spacing:0.5px;position:relative;z-index:1;">👆 点击上方蓝字关注我，获取更多干货</p>
<p style="margin:0;font-size:40px;line-height:1;text-indent:0;">{icon}</p>
<p style="margin:0.3em 0 0;font-size:14px;color:rgba(255,255,255,0.9);text-indent:0;">{city_prefix}{desc} · {temp_display}</p>
</div></section>'''

    return banner


def generate_weather_card(weather: Dict, palette: Dict, city: str = "成都") -> str:
    """
    生成天气预报卡片HTML
    
    Args:
        weather: 天气数据
        palette: 配色方案
        city: 城市名
    
    Returns:
        HTML字符串
    """
    now = datetime.now()
    time_period = get_time_period(now.hour)
    time_cn = get_time_period_cn(time_period)
    
    # 获取星期几
    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    weekday = weekdays[now.weekday()]
    
    # 获取时间段描述
    time_desc = {
        "morning": "早安，新的一天开始了！",
        "noon": "午安，休息一下吧！",
        "evening": "晚安，辛苦了一天！",
        "night": "夜深了，注意休息！",
    }
    greeting = time_desc.get(time_period, "你好！")
    
    gradient_str = ",".join(palette["gradient"])
    
    card_html = f'''<section style="margin:0 0 1.5em;padding:0;border-radius:16px;overflow:hidden;
    box-shadow:0 8px 32px {palette['glow']},0 0 20px {palette['glow']};
    border:2px solid transparent;
    background:linear-gradient(135deg,rgba(240,244,255,0.92),rgba(230,238,255,0.96)) padding-box,
    linear-gradient(135deg,{gradient_str}) border-box;">
    
    <!-- 天气头部 -->
    <div style="background:linear-gradient(135deg,{gradient_str});padding:1.4em 1.5em;">
        <div style="display:flex;align-items:center;justify-content:space-between;">
            <div style="display:flex;align-items:center;gap:12px;">
                <span style="font-size:36px;line-height:1;">{weather['icon']}</span>
                <div>
                    <p style="margin:0;font-size:13px;color:rgba(255,255,255,0.85);letter-spacing:1px;text-indent:0;">
                        {city} · {weather['description']} · {weather['temp']}°C
                    </p>
                    <p style="margin:0.3em 0 0;font-size:18px;color:#fff;font-weight:700;text-indent:0;text-shadow:0 2px 8px rgba(0,0,0,0.2);">
                        {greeting}
                    </p>
                </div>
            </div>
            <div style="text-align:right;">
                <p style="margin:0;font-size:13px;color:rgba(255,255,255,0.85);text-indent:0;">
                    {now.strftime('%m月%d日')} {weekday}
                </p>
                <p style="margin:0.2em 0 0;font-size:15px;color:#fff;font-weight:600;text-indent:0;">
                    {time_cn}
                </p>
            </div>
        </div>
    </div>
    
    <!-- 配色方案信息 -->
    <div style="display:flex;align-items:center;justify-content:space-between;padding:0.8em 1.5em;background:rgba(255,255,255,0.5);border-top:1px solid rgba(0,0,0,0.05);">
        <p style="margin:0;font-size:12px;color:#6b7280;text-indent:0;">
            🎨 今日配色：<span style="color:{palette['primary']};font-weight:600;">{palette['name']}</span>
        </p>
        <div style="display:flex;gap:4px;">
            <span style="display:inline-block;width:14px;height:14px;background:{palette['gradient'][0]};border-radius:50%;box-shadow:0 0 6px {palette['glow']};"></span>
            <span style="display:inline-block;width:14px;height:14px;background:{palette['gradient'][1]};border-radius:50%;box-shadow:0 0 6px {palette['glow']};"></span>
            <span style="display:inline-block;width:14px;height:14px;background:{palette['gradient'][2]};border-radius:50%;box-shadow:0 0 6px {palette['glow']};"></span>
        </div>
    </div>
</section>'''
    
    return card_html


def get_dynamic_palette(city: str = "嘉兴") -> Tuple[Dict, Dict]:
    """
    获取动态配色方案（主入口函数）
    
    Returns:
        (weather_data, palette)
    """
    weather = get_weather(city)
    hour = datetime.now().hour
    palette = generate_palette(weather, hour)
    return weather, palette


WEATHER_NAMES = {
    "sunny": "晴",
    "cloudy": "多云",
    "rainy": "雨",
    "snowy": "雪",
    "foggy": "雾",
    "stormy": "雷暴",
}


def get_weather_style(city: str = None) -> dict:
    """
    获取完整的天气样式信息（供 cover_gen 使用）
    
    Returns:
        {
            "color_scheme": {"primary": str, "accent": str, "name": str},
            "weather": {"type": str, "description": str, "temp": int, "temp_min": int, "temp_max": int},
            "weather_icon": str,
            "time_name": str,
        }
    """
    weather = get_weather(city)
    hour = datetime.now().hour
    palette = generate_palette(weather, hour)
    time_period = get_time_period(hour)
    time_name = get_time_period_cn(time_period)
    
    return {
        "color_scheme": {
            "primary": palette.get("primary", "#00d4ff"),
            "accent": palette.get("gradient", ["#0047ff"])[1] if len(palette.get("gradient", [])) > 1 else "#0047ff",
            "name": palette.get("name", "默认"),
        },
        "weather": {
            "type": weather.get("condition", "cloudy"),
            "description": weather.get("description", "晴"),
            "temp": weather.get("temp", 22),
            "temp_min": weather.get("temp_min", weather.get("temp", 22)),
            "temp_max": weather.get("temp_max", weather.get("temp", 22)),
        },
        "weather_icon": weather.get("icon", "☀️"),
        "time_name": time_name,
    }


def load_color_config() -> dict:
    """加载配色配置（兼容旧接口，返回 palette 字典）"""
    configs = {}
    for condition in ("sunny", "cloudy", "rainy", "snowy", "foggy", "stormy"):
        for period in ("morning", "noon", "evening", "night"):
            weather = {"condition": condition, "temp": 22, "temp_min": 18, "temp_max": 26, "description": WEATHER_NAMES.get(condition, condition), "icon": _get_weather_icon(condition)}
            hour_map = {"morning": 9, "noon": 13, "evening": 18, "night": 22}
            palette = generate_palette(weather, hour_map.get(period, 12))
            configs[f"{condition}-{period}"] = palette
    return {"palettes": configs}


if __name__ == "__main__":
    # 测试
    weather, palette = get_dynamic_palette("成都")
    temp_min = weather.get("temp_min", weather.get("temp", 22))
    temp_max = weather.get("temp_max", weather.get("temp", 22))
    if temp_min != temp_max:
        temp_display = f"{temp_min}°C ~ {temp_max}°C"
    else:
        temp_display = f"{weather['temp']}°C"
    print(f"天气: {weather['icon']} {weather['description']} {temp_display}")
    print(f"配色: {palette['name']}")
    print(f"主色: {palette['primary']}")
    print(f"渐变: {palette['gradient']}")
    
    # 生成天气卡片
    card = generate_weather_card(weather, palette)
    print(f"\n天气卡片HTML已生成（{len(card)}字符）")
