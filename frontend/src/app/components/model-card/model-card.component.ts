import { Component, Input } from '@angular/core';
import { CommonModule }  from '@angular/common';
import { MatIconModule } from '@angular/material/icon';

export interface ModelSummary {
  modelId:       string;
  size:          number;
  createdAt:     Date | null;
  downloads:   number;
  likes:       number;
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

  openOnHuggingFace() {
    window.open(`https://huggingface.co/${this.model.modelId}`, '_blank', 'noopener,noreferrer');
  }
}

