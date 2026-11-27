from pathlib import Path

import pytest

from tools.openapi_pipeline.errors import PipelineError


@pytest.fixture
def packages(tmp_path: Path) -> tuple[Path, Path]:
    before = tmp_path / "old"
    after = tmp_path / "new"
    for package in (before, after):
        (package / "models").mkdir(parents=True)
        (package / "__init__.py").write_text('__all__ = ["Product"]\n')
        (package / "models" / "product.py").write_text(ORIGINAL)
    return before, after


ORIGINAL = """\
class Product(BaseModel):
    name: Optional[StrictStr] = Field(default=None, alias="productName")
    def get(self, foo=None, *, token=None) -> bool: ...
    class_unused = None

class Status(str, Enum):
    VISIBLE = 'visible'
"""


@pytest.mark.parametrize(
    ("old", "new", "symbol"),
    [
        ("Product(BaseModel)", "Replacement(BaseModel)", "Product"),
        ("name: Optional", "title: Optional", "name"),
        ('alias="productName"', 'alias="Name"', "name"),
        ("Optional[StrictStr]", "StrictStr", "name"),
        ("Field(default=None,", "Field(", "name"),
        ("name: Optional", "extra: StrictInt\n    name: Optional", "extra"),
        ("foo=None, *, token=None", "first=None, foo=None, *, token=None", "get"),
        ("*, token=None", "*, token", "get"),
        ("*, token=None", "*, key=None", "get"),
        ("def get(", "async def get(", "get"),
        ("foo=None", "foo: StrictInt=None", "get"),
        ("token=None", "token: StrictStr=None", "get"),
        ("-> bool", "-> str", "get"),
        ("Field(default=None,", "Field(...,", "name"),
        ("'visible'", "'active'", "VISIBLE"),
    ],
)
def test_rejects_incompatible_public_contract(
    packages: tuple[Path, Path], old: str, new: str, symbol: str
) -> None:
    from tools.openapi_pipeline.public_surface import compare_public_surface

    before, after = packages
    (after / "models" / "product.py").write_text(ORIGINAL.replace(old, new))
    with pytest.raises(PipelineError, match=symbol):
        compare_public_surface(before, after)


def test_accepts_new_optional_field_parameter_enum_and_export(packages: tuple[Path, Path]) -> None:
    from tools.openapi_pipeline.public_surface import compare_public_surface

    before, after = packages
    widened = ORIGINAL.replace("Optional[StrictStr]", "Union[StrictStr, StrictInt, None]")
    additions = (
        widened.replace("token=None", "token=None, sort=None").replace(
            "    class_unused", "    price: Optional[float] = None\n    class_unused"
        )
        + "    HIDDEN = 'hidden'\n"
    )
    (after / "models" / "product.py").write_text(additions)
    (after / "__init__.py").write_text('__all__ = ["Product", "Status"]\n')
    compare_public_surface(before, after)


def test_root_reexport_and_module_paths_survive(packages: tuple[Path, Path]) -> None:
    from tools.openapi_pipeline.public_surface import compare_public_surface

    before, after = packages
    (after / "__init__.py").write_text("__all__ = []\n")
    (after / "models" / "product.py").unlink()
    with pytest.raises(PipelineError) as failure:
        compare_public_surface(before, after)
    assert "__init__.py" in str(failure.value) and "Product" in str(failure.value)
    assert "models/product.py" in str(failure.value)


def test_class_may_inherit_previous_fields_from_exported_sibling(
    packages: tuple[Path, Path],
) -> None:
    from tools.openapi_pipeline.public_surface import compare_public_surface

    before, after = packages
    (after / "models" / "parent.py").write_text(
        "class Parent(BaseModel):\n"
        "    name: Optional[StrictStr] = Field(default=None, alias='productName')\n"
    )
    new = ORIGINAL.replace("class Product(BaseModel):", "class Product(Parent):").replace(
        '    name: Optional[StrictStr] = Field(default=None, alias="productName")\n', ""
    )
    (after / "models" / "product.py").write_text(
        "from iikocloud_client.models.parent import Parent\n" + new
    )
    compare_public_surface(before, after)
