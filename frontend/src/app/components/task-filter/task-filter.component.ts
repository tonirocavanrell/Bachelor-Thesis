import { Component, Output, EventEmitter } from '@angular/core';
import { CommonModule, NgFor }            from '@angular/common';
import { FormsModule }                    from '@angular/forms';

import { MatIconModule }      from '@angular/material/icon';
import { MatInputModule }     from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatChipsModule, MatChipSelectionChange }     from '@angular/material/chips';
import { TasksApiService } from 'app/pages/api/tasks-api.service';
import { MatButtonModule } from '@angular/material/button';

import {
  trigger,
  state,
  style,
  transition,
  animate,
  AnimationTriggerMetadata
} from '@angular/animations';

interface TaskGroup {
  name: string;
  chips: string[];
}

@Component({
  selector: 'app-task-filter',
  standalone: true,
  imports: [
    CommonModule,
    NgFor,
    FormsModule,
    MatIconModule,
    MatInputModule,
    MatFormFieldModule,
    MatChipsModule,
    MatButtonModule,
  ],
  animations: [
    // This trigger will animate any element that uses [@expandCollapse]
    trigger('expandCollapse', [
      // State “open” is fully visible (height: auto).
      state(
        'open',
        style({
          height: '*',
          opacity: 1,
          transform: 'scaleY(1)'
        })
      ),
      // State “closed” is hidden (height: 0)
      state(
        'closed',
        style({
          height: '0px',
          opacity: 0,
          transform: 'scaleY(0)'
        })
      ),
      // Transition: open → closed
      transition('open => closed', [
        animate('200ms ease-in')
      ]),
      // Transition: closed → open
      transition('closed => open', [
        animate('200ms ease-out')
      ]),
    ]) as AnimationTriggerMetadata
  ],
  templateUrl: './task-filter.component.html',
  styleUrls: ['./task-filter.component.scss']
})
export class TaskFilterComponent {
  @Output() tasksChange = new EventEmitter<string[]>();

  active = new Set<string>();

  allTasks: TaskGroup[] = [];
  filteredTaskGroups: TaskGroup[] = [];

  collapsedGroups = new Set<string>();

  constructor(private tasksApi: TasksApiService) {}

  ngOnInit() {
    this.tasksApi.getTaskFilters().subscribe({
      next: (groups: TaskGroup[]) => {
        this.allTasks = groups;
        this.filteredTaskGroups = [...this.allTasks];
      },
      error: (err) => {
        console.error('Error al cargar grupos de tareas', err);
      }
    });
  }

  /** When a chip is selected/deselected, emit the new active‐list. */
  toggle(chip: string) {
    if (this.active.has(chip)) {
      this.active.delete(chip);
    } else {
      this.active.add(chip);
    }
    this.tasksChange.emit(Array.from(this.active));
  }

  get selectedTasks(): string[] {
    return Array.from(this.active);
  }

  // accept *just* the array of strings
  onListSelectionChange(values: string[]) {
    this.active = new Set(values);
    this.tasksChange.emit(values);
  }

  onChipSelection(event: MatChipSelectionChange, chip: string) {
    // only respond to actual user clicks
    if (!event.isUserInput) {
      return;
    }

    if (this.active.has(chip)) {
      this.active.delete(chip);
    } else {
      this.active.add(chip);
    }
    this.tasksChange.emit(Array.from(this.active));
  }

  /** Toggle collapsed/open state for a given group name. */
  toggleGroup(groupName: string) {
    if (this.collapsedGroups.has(groupName)) {
      this.collapsedGroups.delete(groupName);
    } else {
      this.collapsedGroups.add(groupName);
    }
  }

  /** Helper for the template: is this group currently collapsed? */
  isCollapsed(groupName: string): boolean {
    return this.collapsedGroups.has(groupName);
  }
}
