from odoo import fields, models

class TodoList(models.Model):
    _name="todo.list"
    _description="Todo List Managememnt"

    name = fields.Char(
        string="Task Name"
    )

    completed = fields.Boolean()
    color = fields.Char()