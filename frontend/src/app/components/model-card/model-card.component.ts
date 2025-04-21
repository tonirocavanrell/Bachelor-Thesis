import { Component, Input } from '@angular/core';
import { CommonModule }  from '@angular/common';
import { MatIconModule } from '@angular/material/icon';

export interface ModelSummary {
  fullName:    string;
  category:    string;
  lastUpdate:  Date | null;
  downloads:   number;
  likes:       number;
  score:       number;
}

@Component({
  selector: 'app-model-card',
  standalone: true,
  imports: [CommonModule, MatIconModule],
  templateUrl: './model-card.component.html',
  styleUrls:  ['./model-card.component.scss']
})
export class ModelCardComponent {
  @Input({ required: true }) model!: ModelSummary;
}
