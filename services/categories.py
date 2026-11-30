from services.errors import DuplicateError, NotFoundError
from services.validators import required_text


class CategoryService:
    def __init__(self, categories):
        self.categories = categories

    def list(self):
        return self.categories.all()

    def get(self, category_id):
        category = self.categories.get_by_id(category_id)
        if category is None:
            raise NotFoundError('Category not found')
        return category

    def create(self, name):
        name = required_text(name, 'Category name is required')
        category = self.categories.add_unique(name)
        if category is None:
            raise DuplicateError('Category already exists')
        return category

    def delete(self, name):
        name = required_text(name, 'Category name is required')
        if not self.categories.remove_by_name(name):
            raise NotFoundError('Category not found')
