/** @odoo-module **/

import { registry } from '@web/core/registry';

import { Component, useState, onWillStart } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class OwlTodoListContainer extends Component {
    setup(){

        // ststic tasks
        this.state = useState({
            task: {name:"", color:"#ff0000", completed:false},
            taskList: [],
            isEdit: false,
            activeId: false
        })

        // catch orm operations
        this.orm = useService("orm");
        this.model = "todo.list"

        // onWillStart is a lifecycle hook that runs before the component is rendered for the first time.
        //  It's perfect for loading initial data.
        onWillStart(async ()=>{
           await this.getAllTasks()
        });
    }

    async getAllTasks(){

        this.state.taskList = await this.orm.searchRead(
            this.model, // model name 
            [], // domain (filters/conditions)
            ["name", "color", "completed"] // fields to retrieve
        );
    }

    // New Task Operation
    
    editTask(task){
        this.state.activeId = task.id;
        this.state.isEdit = true;
        this.state.task = {...task}

    }

    async saveTask(){

        if (!this.state.isEdit){
            await this.orm.create(this.model, [this.state.task]);
        } else {
            await this.orm.write(this.model, [this.state.activeId], this.state.task);
        }
       
        this.state.task = {name: "", color: "#ff0000", completed: false};
        this.state.isEdit = false;
        this.state.activeId = false;
        await this.getAllTasks()
    }

    async deleteTask(task){
        await this.orm.unlink(this.model, [task.id]);
        await this.getAllTasks();
    }

    
}
OwlTodoListContainer.template = 'owl.TodoList';
registry.category('actions').add('owl.action.todo_list_js', OwlTodoListContainer);