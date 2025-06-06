import { Pipe, PipeTransform } from '@angular/core';

@Pipe({
  name: 'bytes',
  standalone: true
})
export class BytesPipe implements PipeTransform {
  transform(value: number | null | undefined, decimals = 2): string {
    if (value == null || isNaN(value)) {
      return '';
    }
    if (value === 0) {
      return '0 bytes';
    }

    const k = 1024;
    // Array of suffixes
    const sizes = ['bytes', 'KB', 'MB', 'GB', 'TB', 'PB'];

    // Figure out which “step” to use
    const i = Math.floor(Math.log(value) / Math.log(k));
    // Divide down to that unit
    const num = parseFloat((value / Math.pow(k, i)).toFixed(decimals));

    return `${num.toLocaleString()} ${sizes[i]}`;
  }
}
