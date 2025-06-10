interface SelectOption {
  value: string;
  label: string;
}

export const sortFieldOptions: SelectOption[] = [
  { value: 'created_at',    label: 'Date Created'   },
  { value: 'downloads',     label: 'Downloads'      },
  { value: 'likes',         label: 'Likes'          },
];
