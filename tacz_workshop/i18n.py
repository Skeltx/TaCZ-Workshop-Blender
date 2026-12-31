# -*- coding: utf-8 -*-
"""UI translations for TaCZ Workshop.

The original Chinese strings are used as message ids (no change to catalog.json
or to any internal bone/collection/object names stored in the .blend assets).
Simplified Chinese locales show the source strings as-is, Russian locales use
the Russian column, and every other locale falls back to English.

To add a language, add another column to _STRINGS and handle its locale code
in tr().
"""
import bpy

# msgid (Simplified Chinese): (English, Русский)
_STRINGS = {
    # ---- bl_info ---------------------------------------------------------
    "3D 视图 > 侧栏 > TaCZ": ("3D View > Sidebar > TaCZ", "3D-вьюпорт > Боковая панель > TaCZ"),
    "追加绑定枪械、独立配件与弹匣，切换当前模型的贴图": (
        "Add rigged guns, separate parts and magazines; switch the current model's skins",
        "Добавление привязанного оружия, отдельных аксессуаров и магазинов; смена текстур текущей модели",
    ),

    # ---- operators / panels -------------------------------------------------
    "添加到 3D 游标": ("Add to 3D Cursor", "Добавить в 3D-курсор"),
    "在 3D 游标处添加独立副本 · ": ("Add a separate copy at the 3D cursor · ", "Добавить отдельную копию в 3D-курсоре · "),
    "无法读取资产，请检查插件安装文件 ": ("Failed to read asset, check the add-on installation files: ", "Не удалось прочитать ассет, проверьте файлы установки аддона: "),
    "已添加 ": ("Added ", "Добавлено: "),
    "应用贴图": ("Apply Skin", "Применить текстуру"),
    "只更换当前模型的贴图及对应网格，保留动画姿势": (
        "Switches only the current model's skin and matching meshes, keeping the animation pose",
        "Меняет только текстуру и соответствующие меши текущей модели, сохраняя позу анимации",
    ),
    "切换弹匣款式": ("Switch Magazine Style", "Сменить тип магазина"),
    "更新当前模型": ("Upgrade Current Model", "Обновить текущую модель"),
    "选择总控或骨架": ("Select Controller or Armature", "Выбрать контроллер или арматуру"),
    "原色预览": ("Original Colors Preview", "Просмотр исходных цветов"),
    "当前视图使用实体纹理与平直照明，显示骨架和叠加层": (
        "Sets the current viewport to Solid with texture color and flat lighting, showing armatures and overlays",
        "Включает во вьюпорте режим Solid с текстурой и плоским светом, показ арматуры и оверлеев",
    ),
    "切换镜盖": ("Toggle Scope Cap", "Переключить крышку прицела"),
    "设置镜盖位置，与视图滑轨同步。鼠标悬停数值按 I 插帧": (
        "Sets the cap position in sync with the viewport slider. Hover a value and press I to keyframe it",
        "Задаёт положение крышки синхронно с ползунком во вьюпорте. Наведите курсор на значение и нажмите I для ключа",
    ),
    "刚性绑定": ("Rigid Bind", "Жёсткая привязка"),

    # ---- panels -------------------------------------------------------------
    "TaCZ  ·  枪械工坊": ("TaCZ  ·  Gun Workshop", "TaCZ  ·  Оружейная мастерская"),
    "添加至 3D 游标": ("Add at 3D Cursor", "Добавить в 3D-курсор"),
    "贴图/模型控制": ("Skin / Model Controls", "Текстуры / управление моделью"),
    "选中工坊模型或骨架": ("Select a workshop model or armature", "Выберите модель мастерской или арматуру"),
    "消音器沿用原版贴图": ("Suppressor uses the stock skin", "Глушитель использует стандартную текстуру"),
    "原版贴图": ("Stock skin", "Стандартная текстура"),
    "弹匣款式": ("Magazine Style", "Тип магазина"),
    "标准": ("Standard", "Стандарт"),
    "加长": ("Extended", "Удлинённый"),
    "扩容 I": ("Extended I", "Расширенный I"),
    "扩容 II": ("Extended II", "Расширенный II"),
    "扩容 III": ("Extended III", "Расширенный III"),
    "备用匣 (-1 跟随)": ("Spare mag (-1 = follow)", "Запасной магазин (-1 = следовать)"),
    "补齐两脚架连接座": ("Add Bipod Mount", "Добавить крепление для сошек"),
    "移除旧弹匣款式栏": ("Remove Old Magazine Style Strip", "Убрать старую панель магазинов"),
    "选中总控": ("Select Controller", "Выбрать контроллер"),
    "姿态模式": ("Pose Mode", "Режим позы"),
    "前后镜盖可分别拖动插帧": (
        "Front and rear lens caps can be dragged and keyframed separately",
        "Переднюю и заднюю крышки прицела можно анимировать отдельно",
    ),
    "前镜盖": ("Front Cap", "Передняя крышка"),
    "后镜盖": ("Rear Cap", "Задняя крышка"),
    "开": ("Open", "Открыть"),
    "合": ("Close", "Закрыть"),
    "独立配件": ("Separate Parts", "Отдельные аксессуары"),
    "斥候 4–10×  ·  含前后翻盖": ("Scout 4–10×  ·  with front and rear caps", "Scout 4–10×  ·  с передней и задней крышками"),
    "弹匣与弹药": ("Magazines & Ammo", "Магазины и боеприпасы"),
    "所属型号": ("Series", "Модель"),

    # ---- catalog: guns & parts ----------------------------------------------
    "精密国际 AWM": ("Accuracy International AWM", "Снайперская винтовка AWM"),
    "格洛克 17": ("Glock 17", "Пистолет Glock 17"),
    "HK-416A5": ("HK-416A5", "HK-416A5"),
    "AK-47": ("AK-47", "AK-47"),
    "M4A1-S": ("M4A1-S", "M4A1-S"),
    "永恒 .50 Z": ("Timeless .50 Z", "Timeless .50 Z"),
    "斥候 4–10× 光学瞄具": ("Scout 4–10× Scope", "Оптический прицел Scout 4–10×"),
    "Coyote 红点瞄具": ("Coyote Red Dot Sight", "Коллиматор Coyote"),
    "KS 战术枪托": ("KS Tactical Stock", "Тактический приклад KS"),
    "AWM 两脚架": ("AWM Bipod", "Сошки для AWM"),
    "M4A1-S 消音器": ("M4A1-S Suppressor", "Глушитель M4A1-S"),

    # ---- catalog: magazine / ammo title suffixes -----------------------------
    "标准弹匣": ("Standard Magazine", "Стандартный магазин"),
    "扩容 I 弹匣": ("Extended I Magazine", "Расширенный магазин I"),
    "扩容 II 弹匣": ("Extended II Magazine", "Расширенный магазин II"),
    "扩容 III 弹匣": ("Extended III Magazine", "Расширенный магазин III"),
    "整弹": ("Full Round", "Патрон в сборе"),
    "弹壳": ("Case", "Гильза"),
    "弹头": ("Bullet", "Пуля"),

    # ---- catalog: full titles ------------------------------------------------
    "精密国际 AWM · 标准弹匣": ("Accuracy International AWM · Standard Magazine", "Снайперская винтовка AWM · Стандартный магазин"),
    "精密国际 AWM · 扩容 I 弹匣": ("Accuracy International AWM · Extended I Magazine", "Снайперская винтовка AWM · Расширенный магазин I"),
    "精密国际 AWM · 整弹": ("Accuracy International AWM · Full Round", "Снайперская винтовка AWM · Патрон в сборе"),
    "精密国际 AWM · 弹壳": ("Accuracy International AWM · Case", "Снайперская винтовка AWM · Гильза"),
    "精密国际 AWM · 弹头": ("Accuracy International AWM · Bullet", "Снайперская винтовка AWM · Пуля"),
    "格洛克 17 · 标准弹匣": ("Glock 17 · Standard Magazine", "Пистолет Glock 17 · Стандартный магазин"),
    "格洛克 17 · 扩容 I 弹匣": ("Glock 17 · Extended I Magazine", "Пистолет Glock 17 · Расширенный магазин I"),
    "格洛克 17 · 整弹": ("Glock 17 · Full Round", "Пистолет Glock 17 · Патрон в сборе"),
    "格洛克 17 · 弹壳": ("Glock 17 · Case", "Пистолет Glock 17 · Гильза"),
    "格洛克 17 · 弹头": ("Glock 17 · Bullet", "Пистолет Glock 17 · Пуля"),
    "HK-416A5 · 标准弹匣": ("HK-416A5 · Standard Magazine", "HK-416A5 · Стандартный магазин"),
    "HK-416A5 · 扩容 I 弹匣": ("HK-416A5 · Extended I Magazine", "HK-416A5 · Расширенный магазин I"),
    "HK-416A5 · 扩容 II 弹匣": ("HK-416A5 · Extended II Magazine", "HK-416A5 · Расширенный магазин II"),
    "HK-416A5 · 扩容 III 弹匣": ("HK-416A5 · Extended III Magazine", "HK-416A5 · Расширенный магазин III"),
    "HK-416A5 · 整弹": ("HK-416A5 · Full Round", "HK-416A5 · Патрон в сборе"),
    "HK-416A5 · 弹壳": ("HK-416A5 · Case", "HK-416A5 · Гильза"),
    "HK-416A5 · 弹头": ("HK-416A5 · Bullet", "HK-416A5 · Пуля"),
    "AK-47 弹匣": ("AK-47 Magazine", "Магазин AK-47"),
    "AK-47 · 整弹": ("AK-47 · Full Round", "AK-47 · Патрон в сборе"),
    "AK-47 · 弹壳": ("AK-47 · Case", "AK-47 · Гильза"),
    "AK-47 · 弹头": ("AK-47 · Bullet", "AK-47 · Пуля"),
    "M4A1-S 弹匣": ("M4A1-S Magazine", "Магазин M4A1-S"),
    "M4A1-S · 整弹": ("M4A1-S · Full Round", "M4A1-S · Патрон в сборе"),
    "M4A1-S · 弹壳": ("M4A1-S · Case", "M4A1-S · Гильза"),
    "M4A1-S · 弹头": ("M4A1-S · Bullet", "M4A1-S · Пуля"),
    "永恒 .50 Z · 标准弹匣": ("Timeless .50 Z · Standard Magazine", "Timeless .50 Z · Стандартный магазин"),
    "永恒 .50 Z · 扩容 I 弹匣": ("Timeless .50 Z · Extended I Magazine", "Timeless .50 Z · Расширенный магазин I"),
    "永恒 .50 Z · 扩容 II 弹匣": ("Timeless .50 Z · Extended II Magazine", "Timeless .50 Z · Расширенный магазин II"),
    "永恒 .50 Z · 扩容 III 弹匣": ("Timeless .50 Z · Extended III Magazine", "Timeless .50 Z · Расширенный магазин III"),
    "永恒 .50 Z · 整弹": ("Timeless .50 Z · Full Round", "Timeless .50 Z · Патрон в сборе"),
    "永恒 .50 Z · 弹壳": ("Timeless .50 Z · Case", "Timeless .50 Z · Гильза"),
    "永恒 .50 Z · 弹头": ("Timeless .50 Z · Bullet", "Timeless .50 Z · Пуля"),

    # ---- catalog: skins (official CS skin names, kept in English) ------------
    "原版": ("Stock", "Стандарт"),
    "二西莫夫": ("Asiimov", "Asiimov"),
    "火神": ("Vulcan", "Vulcan"),
    "火蛇": ("Fire Serpent", "Fire Serpent"),
    "精英之作": ("Elite Build", "Elite Build"),
    "绿色层压板": ("Green Laminate", "Green Laminate"),
    "幽幻深渊": ("Abyssal Apparition", "Abyssal Apparition"),
    "燃料喷射器": ("Fuel Injector", "Fuel Injector"),
    "印花集": ("Printstream", "Printstream"),
    "原子合金": ("Atomic Alloy", "Atomic Alloy"),
    "澜磷": ("Blue Phosphor", "Blue Phosphor"),
    "女火神之炽焰": ("Chantico's Fire", "Chantico's Fire"),
    "隐伏帝王龙": ("Emphorosaur-S", "Emphorosaur-S"),
    "赤红新星": ("Hot Rod", "Hot Rod"),
    "骑士": ("Knight", "Knight"),
    "氮化处理": ("Nitro", "Nitro"),
}

EN = {key: value[0] for key, value in _STRINGS.items()}
RU = {key: value[1] for key, value in _STRINGS.items()}


def tr(text):
    """Return the UI text for the current Blender interface locale."""
    try:
        locale = (bpy.app.translations.locale or "").lower()
    except Exception:
        locale = "en_us"
    if locale.startswith("zh"):
        return text
    table = RU if locale.startswith("ru") else EN
    return table.get(text) or EN.get(text) or text
