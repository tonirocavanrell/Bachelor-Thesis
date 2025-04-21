import { Component, EventEmitter, Output } from '@angular/core';
import { NgFor, CommonModule } from '@angular/common';
import { MatIconModule }     from '@angular/material/icon';
import { MatInputModule }    from '@angular/material/input';
import { MatFormFieldModule, MatLabel } from '@angular/material/form-field';
import { MatChipsModule }    from '@angular/material/chips';
import { FormsModule }          from '@angular/forms';

@Component({
  selector: 'app-task-filter',
  standalone: true,
  imports: [
    CommonModule, NgFor, FormsModule,
    MatIconModule, MatInputModule,
    MatFormFieldModule, MatChipsModule
  ],
  templateUrl: './task-filter.component.html',
  styleUrls:  ['./task-filter.component.scss']
})
export class TaskFilterComponent {
  @Output() tasksChange = new EventEmitter<string[]>();

  query = '';
  active = new Set<string>();

  taskGroups = [
    {
      name : 'Software Development',
      chips: [
        'Code generation',
        'Code completion',
        'Data analysis',
        'Program synthesis',
        'Code understanding',
        'Code summarization',
        'Code translation',
        'Code search',
        'API recommendation',
        'Code comment generation',
        'Code representation',
        'Instruction generation',
        'Code recommendation',
        'Type inference',
        'Code editing'
      ]
    },
    {
      name : 'Software maintenance',
      chips: [
        'Sentiment analysis',
        'Debugging',
        'Code review',
        'Program repair',
        'Code clone detection',
        'Code revision',
        'Duplicate bug report detection'
      ]
    },
    {
      name : 'Software quality assurance',
      chips: [
        'Test generation',
        'Defect detection',
        'Decompilation',
        'Vulnerability detection',
        'Testing automation',
        'Verification',
        'Static analysis',
        'Test prediction'
      ]
    },
    {
      name : 'Software design',
      chips: [
        'Rapid prototyping',
        'System design'
      ]
    },
    {
      name : 'Requirements engineering',
      chips: [
        'Requirements classification'
      ]
    },
    {
      name : 'Software management',
      chips: []           // (no specific chips shown in the screenshot)
    }
  ];

  toggle(chip: string) {
    this.active.has(chip) ? this.active.delete(chip) : this.active.add(chip);
    this.tasksChange.emit([...this.active]);
  }
}
