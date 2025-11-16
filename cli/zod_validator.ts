
import fs from 'fs';
import path from 'path';
import { z } from 'zod';

async function main() {
    const schemaPath = process.argv[2];
    const dataPath = process.argv[3];

    const schemaName = path.basename(schemaPath, '.ts');
    const schemaNameCapitalized = schemaName.charAt(0).toUpperCase() + schemaName.slice(1) + 'Schema';

    const schemaModule = await import(`file://${path.resolve(schemaPath)}`);
    const schema = schemaModule[schemaNameCapitalized];

    const data = JSON.parse(fs.readFileSync(dataPath, 'utf-8'));

    try {
        schema.parse(data);
        process.exit(0);
    } catch (error) {
        console.log(JSON.stringify(error, null, 2));
        process.exit(1);
    }
}

main();
