// src/app/components/task-filter/task-filter.component.ts

import { Component, Output, EventEmitter } from '@angular/core';
import { CommonModule, NgFor }            from '@angular/common';
import { FormsModule }                    from '@angular/forms';

import { MatIconModule }      from '@angular/material/icon';
import { MatInputModule }     from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatChipsModule }     from '@angular/material/chips';
import { TasksApiService } from 'src/app/pages/api/tasks-api.service';


interface TaskGroup {
  name: string;
  chips: string[];
}

@Component({
  selector: 'app-task-filter',
  standalone: true,
  imports: [
    CommonModule,       // for *ngFor
    NgFor,              // also for *ngFor (explicit)
    FormsModule,        // for [(ngModel)]
    MatIconModule,      // for <mat-icon>
    MatInputModule,     // for <input matInput>
    MatFormFieldModule, // for <mat-form-field>
    MatChipsModule      // <<< without this, <mat-chip-list> and <mat-chip> are unknown
  ],
  templateUrl: './task-filter.component.html',
  styleUrls: ['./task-filter.component.scss']
})
export class TaskFilterComponent {
  @Output() tasksChange = new EventEmitter<string[]>();

  active = new Set<string>();

  allTasks: TaskGroup[] = [];
  filteredTaskGroups: TaskGroup[] = [];

  constructor(private tasksApi: TasksApiService) {}

  ngOnInit() {
    this.tasksApi.getTaskFilters().subscribe({
      next: (groups: TaskGroup[]) => {
        this.allTasks = groups;
        // En un principio mostramos todos
        this.filteredTaskGroups = [...this.allTasks];
      },
      error: (err) => {
        console.error('Error al cargar grupos de tareas', err);
      }
    });
  }

  toggle(chip: string) {
    if (this.active.has(chip)) {
      this.active.delete(chip);
    } else {
      this.active.add(chip);
    }
    this.tasksChange.emit(Array.from(this.active));
  }
}
