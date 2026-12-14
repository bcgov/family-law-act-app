
export function allFilesSupported(files: FileList | File[], mimeTypes: string[]): boolean {
    return Array.from(files).every(file => mimeTypes.includes(file.type));
}

export function getUploadAccept(mimeTypes: string[]): string {
    return mimeTypes.join(',');
}

export function getUnsupportedUploadMessage(mimeTypes: string[]): string {
    return mimeTypes.length
        ? `Unsupported file type. Only ${mimeTypes.map(mimeType => mimeType.split('/')[1].toUpperCase()).join(', ')} files can be uploaded.`
        : 'Upload settings are unavailable. Please reload the page.';
}
