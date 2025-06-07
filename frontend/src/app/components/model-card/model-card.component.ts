import { Component, Input } from '@angular/core';
import { CommonModule }  from '@angular/common';
import { MatIconModule } from '@angular/material/icon';
import { BytesPipe } from 'app/services/bytes.pipe';

export interface TaskWithReasoning {
  name: string;
  reasoning?: string;
}

export interface ModelSummary {
  modelId:    string;
  size:       number;
  createdAt:  Date | null;
  downloads:  number;
  likes:      number;
  tasks:      TaskWithReasoning[];
}

@Component({
  selector: 'app-model-card',
  standalone: true,
  imports: [CommonModule, MatIconModule, BytesPipe], 
  templateUrl: './model-card.component.html',
  styleUrls:  ['./model-card.component.scss']
})
export class ModelCardComponent {
  @Input({ required: true }) model!: ModelSummary;

  showTasks = false;

  get author(): string {
    // If there is no slash, just return the whole thing
    const parts = this.model.modelId.split('/');
    return parts[0] || this.model.modelId;
  }

  get repoName(): string {
    const parts = this.model.modelId.split('/');
    return parts.length > 1 ? parts.slice(1).join('/') : ''; 
  }

  get authorUrl(): string {
    return `https://huggingface.co/${this.author}`;
  }

  get repoUrl(): string {
    return `https://huggingface.co/${this.model.modelId}`;
  }

  openOnHuggingFace(): void {
    window.open(this.repoUrl, '_blank', 'noopener,noreferrer');
  }

  openAuthorPage(): void {
    window.open(this.authorUrl, '_blank', 'noopener,noreferrer');
  }

  toggleTasks(): void {
    this.showTasks = !this.showTasks;
  }
}