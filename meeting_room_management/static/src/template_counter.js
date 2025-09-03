/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component, useState } from "@odoo/owl";
// Define the Counter component
export class Counter extends Component {

   static template = "meeting_room_management.Counter";

    setup() {
        this.state = useState({ value: 0 });  
      
    }
    // Increment method to increase the counter value
    increment() {
        this.state.value++;
    }
}
// Register the Counter component in the Systray menu
const systrayItem = {
    Component: Counter,  // Register the component in the systray
};
registry.category("systray").add("counter_systray", systrayItem, { sequence: 0 });
